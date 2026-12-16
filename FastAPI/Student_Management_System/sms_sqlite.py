# ============================================================
# 🎓 FastAPI Student Management System (CRUD) - SQLite Version
# ============================================================

from fastapi import FastAPI, HTTPException, Depends, status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker, Session

# ------------------------------------------------------------
# 🚀 Create FastAPI App
# ------------------------------------------------------------
app = FastAPI(
    title="Student Management System",
    description="A basic CRUD API built with FastAPI and SQLite",
    version="1.0.0",
)

# ------------------------------------------------------------
# 🗄️ Database Configuration
# ------------------------------------------------------------
DATABASE_URL = "sqlite:///./students.db"

engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(bind=engine)

Base = declarative_base()

# ------------------------------------------------------------
# 🧱 Database Model (Table)
# ------------------------------------------------------------
class StudentDB(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)  # auto-generated
    name = Column(String, nullable=False)
    age = Column(Integer, nullable=False)
    course = Column(String, nullable=False)
    marks = Column(Float, nullable=False)

# Create table
Base.metadata.create_all(bind=engine)

# ------------------------------------------------------------
# 🧾 Pydantic Schemas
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


# Response model: reads data directly from the database object
class Student(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    age: int
    course: str
    marks: float

# ------------------------------------------------------------
# 🔌 Dependency (DB Session)
# ------------------------------------------------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ------------------------------------------------------------
# 🏠 Home Route
# ------------------------------------------------------------
@app.get("/")
def home():
    return {"message": "Welcome to Student Management System API (SQLite) 🚀"}

# ------------------------------------------------------------
# ✅ 1. ADD A STUDENT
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
# ✅ 2. GET ALL STUDENTS
# ------------------------------------------------------------
@app.get("/students")
def get_all_students(db: Session = Depends(get_db)):
    students = db.query(StudentDB).all()
    return [Student.model_validate(s) for s in students]

# ------------------------------------------------------------
# ✅ 3. GET ONE STUDENT USING ID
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
# ✅ 4. UPDATE A STUDENT USING ID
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
# ✅ 5. DELETE A STUDENT USING ID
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

# ------------------------------------------------------------
# ▶️ Run Server
# ------------------------------------------------------------
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
