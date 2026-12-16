from typing import List

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field


app = FastAPI(
    title="Student Management System",
    description="A basic CRUD API built with FastAPI",
    version="1.0.0",
)


# Temporary in-memory storage (data will reset when the server restarts)
students = []
next_student_id = 1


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


@app.get("/")
def home():
    return {"message": "Welcome to Student Management System API"}


# 1. Add a student
@app.post("/students", status_code=status.HTTP_201_CREATED)
def add_student(student: StudentCreate):
    global next_student_id

    new_student = {
        "id": next_student_id,
        "name": student.name,
        "age": student.age,
        "course": student.course,
        "marks": student.marks,
    }

    students.append(new_student)
    next_student_id += 1

    return {
        "message": "Student added successfully",
        "student": new_student,
    }


# 2. Get all students
@app.get("/students")
def get_all_students():
    return students


# 3. Get one student using ID
@app.get("/students/{student_id}")
def get_student_by_id(student_id: int):
    for student in students:
        if student["id"] == student_id:
            return student

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Student not found",
    )


# 4. Update a student using ID
@app.put("/students/{student_id}")
def update_student(student_id: int, updated_data: StudentUpdate):
    for student in students:
        if student["id"] == student_id:
            student["name"] = updated_data.name
            student["age"] = updated_data.age
            student["course"] = updated_data.course
            student["marks"] = updated_data.marks

            return {
                "message": "Student updated successfully",
                "student": student,
            }

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Student not found",
    )


# 5. Delete a student using ID
@app.delete("/students/{student_id}")
def delete_student(student_id: int):
    for index, student in enumerate(students):
        if student["id"] == student_id:
            students.pop(index)
            return {"message": "Student deleted successfully"}

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Student not found",
    )
