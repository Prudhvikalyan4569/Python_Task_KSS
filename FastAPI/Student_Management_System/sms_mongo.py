# ============================================================
# 🎓 FastAPI Student Management System - MongoDB Atlas + MongoEngine
# pip install fastapi uvicorn mongoengine pymongo certifi
# ============================================================


import certifi
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from mongoengine import connect, Document, IntField, StringField, FloatField

# ------------------------------------------------------------
# 🚀 FastAPI App
# ------------------------------------------------------------
app = FastAPI(
    title="Student Management System",
    description="A basic CRUD API built with FastAPI and MongoDB Atlas",
    version="1.0.0",
)

# ------------------------------------------------------------
# 🌐 MongoDB Atlas Connection
# ------------------------------------------------------------
# Keep your real credentials out of the code: set the MONGO_URL
# environment variable (or put it in a .env file that is not shared).
#
# mongodb+srv://username:password@clustername.xxxxx.mongodb.net/student_db?retryWrites=true&w=majority
#   username / password -> your Atlas database user
#   clustername.xxxxx   -> your cluster URL
#   student_db          -> database name
MONGO_URL = "mongodb+srv://prudhvichinku_db_user:prudhvi4569@cluster0.rmm7gip.mongodb.net/student_db?retryWrites=true&w=majority"

connect(host=MONGO_URL, tlsCAFile=certifi.where())


# ------------------------------------------------------------
# 🧱 MongoDB Model (Like SQLAlchemy Model)
# ------------------------------------------------------------
class StudentDB(Document):
    id = IntField(primary_key=True)
    name = StringField(required=True)
    age = IntField(required=True)
    course = StringField(required=True)
    marks = FloatField(required=True)

    meta = {
        "collection": "students"
    }


# ------------------------------------------------------------
# 🧾 Pydantic Schemas
# ------------------------------------------------------------
# Request body model: fields required when adding a student
class StudentCreate(BaseModel):
    name: str = Field(..., min_length=1, examples=["Rahul"])
    age: int = Field(..., gt=0, examples=[21])
    course: str = Field(..., min_length=1, examples=["Python"])
    marks: float = Field(..., ge=0, le=100, examples=[85])


# Request body model: fields required when updating a student
class StudentUpdate(BaseModel):
    name: str = Field(..., min_length=1, examples=["Rahul"])
    age: int = Field(..., gt=0, examples=[22])
    course: str = Field(..., min_length=1, examples=["FastAPI"])
    marks: float = Field(..., ge=0, le=100, examples=[90])


# ------------------------------------------------------------
# 🔧 Helpers
# ------------------------------------------------------------
def student_to_dict(student: StudentDB) -> dict:
    return {
        "id": student.id,
        "name": student.name,
        "age": student.age,
        "course": student.course,
        "marks": student.marks,
    }


def get_next_student_id() -> int:
    # Highest existing ID + 1 (starts at 1 for an empty collection)
    last_student = StudentDB.objects.order_by("-id").first()
    return last_student.id + 1 if last_student else 1


# ------------------------------------------------------------
# 🏠 Home Route
# ------------------------------------------------------------
@app.get("/")
def home():
    return {"message": "Welcome to Student Management System API (MongoDB Atlas 🚀)"}


# ------------------------------------------------------------
# ✅ 1. ADD A STUDENT
# ------------------------------------------------------------
@app.post("/students", status_code=status.HTTP_201_CREATED)
def add_student(student: StudentCreate):

    new_student = StudentDB(
        id=get_next_student_id(),
        name=student.name,
        age=student.age,
        course=student.course,
        marks=student.marks,
    )

    new_student.save()

    return {
        "message": "Student added successfully",
        "student": student_to_dict(new_student),
    }


# ------------------------------------------------------------
# ✅ 2. GET ALL STUDENTS
# ------------------------------------------------------------
@app.get("/students")
def get_all_students():

    students = StudentDB.objects()

    data = [student_to_dict(student) for student in students]

    return {
        "count": len(data),
        "data": data,
    }


# ------------------------------------------------------------
# ✅ 3. GET ONE STUDENT USING ID
# ------------------------------------------------------------
@app.get("/students/{student_id}")
def get_student_by_id(student_id: int):

    student = StudentDB.objects(id=student_id).first()

    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found",
        )

    return student_to_dict(student)


# ------------------------------------------------------------
# ✅ 4. UPDATE A STUDENT USING ID
# ------------------------------------------------------------
@app.put("/students/{student_id}")
def update_student(student_id: int, updated_data: StudentUpdate):

    student = StudentDB.objects(id=student_id).first()

    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found",
        )

    student.name = updated_data.name
    student.age = updated_data.age
    student.course = updated_data.course
    student.marks = updated_data.marks

    student.save()

    return {
        "message": "Student updated successfully",
        "student": student_to_dict(student),
    }


# ------------------------------------------------------------
# ✅ 5. DELETE A STUDENT USING ID
# ------------------------------------------------------------
@app.delete("/students/{student_id}")
def delete_student(student_id: int):

    student = StudentDB.objects(id=student_id).first()

    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found",
        )

    student.delete()

    return {"message": "Student deleted successfully"}
