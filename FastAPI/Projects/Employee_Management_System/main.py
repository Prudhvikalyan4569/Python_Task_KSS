"""
=============================================================================
 PROJECT TITLE : Employee Management System
 TECH STACK    : Python, FastAPI, SQLAlchemy, MySQL
=============================================================================
 DESCRIPTION
   A REST API to manage employee records, departments, salaries and
   attendance details.

 API LIST
   POST    /employees                      -> Add employee
   GET     /employees                      -> Get all employees
   GET     /employees/{id}                 -> Get employee by ID
   PUT     /employees/{id}                 -> Update employee
   DELETE  /employees/{id}                 -> Delete employee
   GET     /employees/department/{name}    -> Get employees by department
   POST    /attendance/{id}                -> Mark attendance
   GET     /attendance                     -> Get attendance records
   GET     /high-salary-employees          -> Get employees with high salary
   GET     /search-employee/{name}         -> Search employee by name

 HOW TO RUN
   1. Create the database in MySQL :  CREATE DATABASE employee_db;
   2. Set your MySQL username and password in DATABASE_URL below
   3. pip install -r requirements.txt
   4. uvicorn main:app --reload
   5. Open http://127.0.0.1:8000/docs to test the APIs (Swagger UI)
=============================================================================
"""

from datetime import date as date_type          # renamed so it doesn't clash with the "date" column name
from typing import List, Optional

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, EmailStr, Field
from sqlalchemy import (Column, Date, Enum, Float, ForeignKey, Integer, String,
                        UniqueConstraint, create_engine)
from sqlalchemy.orm import Session, declarative_base, sessionmaker

# =============================================================================
# 1. DATABASE CONFIGURATION (MySQL)
# =============================================================================
# Connection string format:
#   mysql+pymysql://<username>:<password>@<host>:<port>/<database_name>
# >>> CHANGE THIS LINE: put your MySQL username, password and database name <<<
DATABASE_URL = "mysql+pymysql://root:Prudhvi%404569@localhost:3306/employee_db"

# The engine is the actual connection to MySQL.
# pool_pre_ping=True checks that a connection is alive before using it.
engine = create_engine(DATABASE_URL, pool_pre_ping=True)

# SessionLocal creates a new database session (a "conversation" with the DB)
# for every request.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base is the parent class for all our table models.
Base = declarative_base()


# =============================================================================
# 2. DATABASE MODELS (each class = one MySQL table)
# =============================================================================
class Employee(Base):
    """Table: employees - stores basic employee details and salary."""
    __tablename__ = "employees"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)  # unique ID, auto-generated
    name = Column(String(100), nullable=False, index=True)                  # employee name (indexed for faster search)
    email = Column(String(120), nullable=False, unique=True)                # must be unique for every employee
    department = Column(String(100), nullable=False, index=True)            # e.g. IT, HR, Finance
    position = Column(String(100), nullable=True)                           # job title (optional)
    salary = Column(Float, nullable=False)                                  # monthly/annual salary


class Attendance(Base):
    """Table: attendance - one row per employee per day."""
    __tablename__ = "attendance"

    # An employee can have only ONE attendance record for a given date.
    __table_args__ = (UniqueConstraint("employee_id", "date", name="uq_emp_date"),)

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    # Foreign key links this record to an employee in the employees table.
    employee_id = Column(Integer, ForeignKey("employees.id", ondelete="CASCADE"), nullable=False)
    date = Column(Date, nullable=False)                                      # attendance date
    status = Column(Enum("Present", "Absent", "Leave", name="attendance_status"),
                    nullable=False, default="Present")                       # only these 3 values allowed


# Automatically create the tables in MySQL if they don't already exist.
Base.metadata.create_all(bind=engine)


# =============================================================================
# 3. PYDANTIC SCHEMAS (define and validate the JSON sent/received by the API)
# =============================================================================
class EmployeeBase(BaseModel):
    """Fields common to creating and returning an employee."""
    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr                                   # validates proper email format
    department: str = Field(..., min_length=1, max_length=100)
    position: Optional[str] = None
    salary: float = Field(..., gt=0)                  # salary must be greater than 0


class EmployeeCreate(EmployeeBase):
    """Request body for POST /employees."""
    pass


class EmployeeUpdate(BaseModel):
    """Request body for PUT /employees/{id}. All fields optional so you can
    update only the fields you want (e.g. just the salary)."""
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    department: Optional[str] = None
    position: Optional[str] = None
    salary: Optional[float] = Field(None, gt=0)


class EmployeeOut(EmployeeBase):
    """Response format for an employee (includes the generated id)."""
    model_config = ConfigDict(from_attributes=True)   # lets Pydantic read SQLAlchemy objects
    id: int


class AttendanceCreate(BaseModel):
    """Optional request body for POST /attendance/{id}."""
    date: Optional[date_type] = None                  # if not given, today's date is used
    status: str = Field("Present", pattern="^(Present|Absent|Leave)$")


class AttendanceOut(BaseModel):
    """Response format for an attendance record."""
    model_config = ConfigDict(from_attributes=True)
    id: int
    employee_id: int
    date: date_type
    status: str


# =============================================================================
# 4. APP SETUP AND HELPER FUNCTIONS
# =============================================================================
app = FastAPI(title="Employee Management System", version="1.0.0")


def get_db():
    """Dependency: opens a DB session for each request and always closes it
    afterwards, even if an error occurs."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_employee_or_404(db: Session, emp_id: int) -> Employee:
    """Helper: fetch an employee by ID or raise a 404 error if not found.
    Reused by several endpoints to avoid repeating the same code."""
    emp = db.query(Employee).filter(Employee.id == emp_id).first()
    if not emp:
        raise HTTPException(status_code=404, detail="Employee not found")
    return emp


# =============================================================================
# 5. EMPLOYEE APIs
# =============================================================================
@app.post("/employees", response_model=EmployeeOut, status_code=201)
def add_employee(payload: EmployeeCreate, db: Session = Depends(get_db)):
    """POST /employees - Add a new employee."""
    # Reject duplicate emails
    if db.query(Employee).filter(Employee.email == payload.email).first():
        raise HTTPException(status_code=400, detail="Email already exists")
    emp = Employee(**payload.model_dump())   # convert request data into a DB object
    db.add(emp)                              # stage the insert
    db.commit()                              # save to MySQL
    db.refresh(emp)                          # reload to get the auto-generated id
    return emp


@app.get("/employees", response_model=List[EmployeeOut])
def get_all_employees(db: Session = Depends(get_db)):
    """GET /employees - Return all employees."""
    return db.query(Employee).all()


# NOTE: This route has 3 path segments, so it never conflicts with /employees/{id}.
@app.get("/employees/department/{name}", response_model=List[EmployeeOut])
def get_employees_by_department(name: str, db: Session = Depends(get_db)):
    """GET /employees/department/{name} - Employees in a department (case-insensitive)."""
    return db.query(Employee).filter(Employee.department.ilike(name)).all()


@app.get("/employees/{id}", response_model=EmployeeOut)
def get_employee_by_id(id: int, db: Session = Depends(get_db)):
    """GET /employees/{id} - Return one employee, or 404 if not found."""
    return get_employee_or_404(db, id)


@app.put("/employees/{id}", response_model=EmployeeOut)
def update_employee(id: int, payload: EmployeeUpdate, db: Session = Depends(get_db)):
    """PUT /employees/{id} - Update an employee's details."""
    emp = get_employee_or_404(db, id)
    # exclude_unset=True -> only the fields the client actually sent
    data = payload.model_dump(exclude_unset=True)

    # If the email is being changed, make sure no OTHER employee already uses it
    if "email" in data:
        clash = db.query(Employee).filter(Employee.email == data["email"], Employee.id != id).first()
        if clash:
            raise HTTPException(status_code=400, detail="Email already exists")

    # Apply each changed field to the employee object
    for key, value in data.items():
        setattr(emp, key, value)
    db.commit()
    db.refresh(emp)
    return emp


@app.delete("/employees/{id}")
def delete_employee(id: int, db: Session = Depends(get_db)):
    """DELETE /employees/{id} - Delete an employee and their attendance records."""
    emp = get_employee_or_404(db, id)
    # Remove attendance first so the foreign key doesn't block the delete
    db.query(Attendance).filter(Attendance.employee_id == id).delete()
    db.delete(emp)
    db.commit()
    return {"message": f"Employee {id} deleted successfully"}


# =============================================================================
# 6. ATTENDANCE APIs
# =============================================================================
@app.post("/attendance/{id}", response_model=AttendanceOut, status_code=201)
def mark_attendance(id: int, payload: Optional[AttendanceCreate] = None,
                    db: Session = Depends(get_db)):
    """POST /attendance/{id} - Mark attendance for an employee.
    With no body it marks 'Present' for today. You can also send a date/status."""
    get_employee_or_404(db, id)                       # make sure the employee exists
    payload = payload or AttendanceCreate()           # use defaults if no body was sent
    day = payload.date or date_type.today()

    # Prevent marking attendance twice for the same employee on the same day
    exists = db.query(Attendance).filter(Attendance.employee_id == id, Attendance.date == day).first()
    if exists:
        raise HTTPException(status_code=400, detail=f"Attendance already marked for {day}")

    record = Attendance(employee_id=id, date=day, status=payload.status)
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@app.get("/attendance", response_model=List[AttendanceOut])
def get_attendance_records(db: Session = Depends(get_db)):
    """GET /attendance - All attendance records, newest first."""
    return db.query(Attendance).order_by(Attendance.date.desc()).all()


# =============================================================================
# 7. EXTRA QUERY APIs
# =============================================================================
@app.get("/high-salary-employees", response_model=List[EmployeeOut])
def get_high_salary_employees(min_salary: float = 50000, db: Session = Depends(get_db)):
    """GET /high-salary-employees - Employees earning MORE than min_salary.
    Default is 50000. Example: /high-salary-employees?min_salary=70000"""
    return db.query(Employee).filter(Employee.salary > min_salary).order_by(Employee.salary.desc()).all()


@app.get("/search-employee/{name}", response_model=List[EmployeeOut])
def search_employee_by_name(name: str, db: Session = Depends(get_db)):
    """GET /search-employee/{name} - Partial, case-insensitive name search.
    Example: /search-employee/ravi matches 'Ravi Kumar'."""
    return db.query(Employee).filter(Employee.name.ilike(f"%{name}%")).all()