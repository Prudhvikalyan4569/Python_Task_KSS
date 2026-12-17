# ============================================================
# 🎓 FastAPI Student Management System (CRUD) - MySQL Version
# pip install fastapi uvicorn sqlalchemy pymysql
# ============================================================

from fastapi import FastAPI, HTTPException, Depends, status
from pydantic import BaseModel, Field, ConfigDict
from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.orm import declarative_base, sessionmaker, Session

# ------------------------------------------------------------
# 🚀 App
# ------------------------------------------------------------
app = FastAPI(
    title="Student Management System",
    description="A basic CRUD API built with FastAPI and MySQL",
    version="1.0.0",
)

# ------------------------------------------------------------
# 🗄️ MySQL Configuration
# ------------------------------------------------------------
# Format: mysql+pymysql://username:password@hostname:port/database_name
# If your password has special characters, encode them (e.g. @ -> %40)
DATABASE_URL = "mysql+pymysql://root:Prudhvi%404569@localhost:3306/student_db"
engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(bind=engine)

Base = declarative_base()

# ------------------------------------------------------------
# 🧱 Table Model
# ------------------------------------------------------------
class StudentDB(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    age = Column(Integer, nullable=False)
    course = Column(String(255), nullable=False)
    marks = Column(Float, nullable=False)

# Create table
Base.metadata.create_all(bind=engine)

# ------------------------------------------------------------
# 🧾 Schemas (Pydantic)
# ------------------------------------------------------------
# Request body: fields required when adding a student
class StudentCreate(BaseModel):
    name: str = Field(..., min_length=1, examples=["Rahul"])
    age: int = Field(..., gt=0, examples=[21])
    course: str = Field(..., min_length=1, examples=["Python"])
    marks: float = Field(..., ge=0, le=100, examples=[85])


# Request body: fields required when updating a student
class StudentUpdate(BaseModel):
    name: str = Field(..., min_length=1, examples=["Rahul"])
    age: int = Field(..., gt=0, examples=[22])
    course: str = Field(..., min_length=1, examples=["FastAPI"])
    marks: float = Field(..., ge=0, le=100, examples=[90])


# Response model: student data returned from the database
class Student(BaseModel):
    id: int
    name: str
    age: int
    course: str
    marks: float

    model_config = ConfigDict(from_attributes=True)

# ------------------------------------------------------------
# 🔌 DB Dependency
# ------------------------------------------------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ------------------------------------------------------------
# 🏠 Home
# ------------------------------------------------------------
@app.get("/")
def home():
    return {"message": "Welcome to Student Management System API 🎓"}

# ------------------------------------------------------------
# ✅ CREATE - Add a student
# ------------------------------------------------------------
@app.post("/students", status_code=status.HTTP_201_CREATED)
def add_student(student: StudentCreate, db: Session = Depends(get_db)):
    new_student = StudentDB(
        name=student.name,
        age=student.age,
        course=student.course,
        marks=student.marks,
    )

    db.add(new_student)
    db.commit()
    db.refresh(new_student)

    return {
        "message": "Student added successfully",
        "student": Student.model_validate(new_student),
    }

# ------------------------------------------------------------
# ✅ READ ALL - Get all students
# ------------------------------------------------------------
@app.get("/students")
def get_all_students(db: Session = Depends(get_db)):
    students = db.query(StudentDB).all()
    return {
        "count": len(students),
        "data": [Student.model_validate(s) for s in students],
    }

# ------------------------------------------------------------
# ✅ READ ONE - Get one student using ID
# ------------------------------------------------------------
@app.get("/students/{student_id}")
def get_student_by_id(student_id: int, db: Session = Depends(get_db)):
    student = db.query(StudentDB).filter(StudentDB.id == student_id).first()

    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found",
        )

    return Student.model_validate(student)

# ------------------------------------------------------------
# ✅ UPDATE - Update a student using ID
# ------------------------------------------------------------
@app.put("/students/{student_id}")
def update_student(
    student_id: int,
    updated_data: StudentUpdate,
    db: Session = Depends(get_db),
):
    student = db.query(StudentDB).filter(StudentDB.id == student_id).first()

    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found",
        )

    student.name = updated_data.name
    student.age = updated_data.age
    student.course = updated_data.course
    student.marks = updated_data.marks

    db.commit()
    db.refresh(student)

    return {
        "message": "Student updated successfully",
        "student": Student.model_validate(student),
    }

# ------------------------------------------------------------
# ✅ DELETE - Delete a student using ID
# ------------------------------------------------------------
@app.delete("/students/{student_id}")
def delete_student(student_id: int, db: Session = Depends(get_db)):
    student = db.query(StudentDB).filter(StudentDB.id == student_id).first()

    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found",
        )

    db.delete(student)
    db.commit()

    return {"message": "Student deleted successfully"}
