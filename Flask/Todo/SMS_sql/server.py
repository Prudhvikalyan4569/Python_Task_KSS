"""Student Management System - Flask + MySQL (SQLite backup if MySQL is not available)."""
import os

from flask import Flask, jsonify, render_template, request
from sqlalchemy import Column, Float, Integer, String, create_engine, text
from sqlalchemy.engine import URL
from sqlalchemy.orm import declarative_base, sessionmaker

# ---------- Database settings (change to match your MySQL) ----------
MYSQL_USER = os.getenv("MYSQL_USER", "root")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "Prudhvi@4569")
MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3306"))
MYSQL_DB = os.getenv("MYSQL_DB", "student_db")


def connect_database():
    """Use MySQL (creating the database if needed), otherwise a local SQLite file."""
    settings = "mysql+pymysql://root:Prudhvi%404569@localhost:3306/student_db"
    try:
        server = create_engine(URL.create("mysql+pymysql", **settings))
        with server.begin() as conn:
            conn.execute(text(f"CREATE DATABASE IF NOT EXISTS `{MYSQL_DB}`"))
        server.dispose()
        url = URL.create("mysql+pymysql", database=MYSQL_DB, **settings)
        return create_engine(url, pool_pre_ping=True), "MySQL"
    except Exception as error:
        print(f"\nMySQL not available: {error}\nUsing SQLite file students.db instead.\n")
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "students.db")
        return create_engine(f"sqlite:///{path}"), "SQLite"


engine, database_name = connect_database()
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()


class Student(Base):
    __tablename__ = "students"
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    age = Column(Integer, nullable=False)
    course = Column(String(100), nullable=False)
    marks = Column(Float, nullable=False)

    def to_dict(self):
        return {"id": self.id, "name": self.name, "age": self.age,
                "course": self.course, "marks": self.marks}


Base.metadata.create_all(engine)
app = Flask(__name__)


def error(message, code):
    return jsonify({"detail": message}), code


def read_student():
    """Validate the request body. Returns (data, error_message)."""
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return None, "Send a JSON body."
    name = str(data.get("name") or "").strip()
    course = str(data.get("course") or "").strip()
    if not 1 <= len(name) <= 100 or not 1 <= len(course) <= 100:
        return None, "Name and course are required (up to 100 characters)."
    try:
        age = int(str(data.get("age")))
        marks = float(str(data.get("marks")))
    except ValueError:
        return None, "Age must be a whole number and marks must be a number."
    if not 0 < age <= 150:
        return None, "Age must be between 1 and 150."
    if not 0 <= marks <= 100:
        return None, "Marks must be between 0 and 100."
    return {"name": name, "age": age, "course": course, "marks": marks}, None


@app.get("/")
def home():
    return render_template("index.html", database=database_name)


@app.post("/students")
def add_student():
    data, message = read_student()
    if message:
        return error(message, 422)
    with SessionLocal() as db:
        student = Student(**data)
        db.add(student)
        db.commit()
        return jsonify({"message": "Student added successfully",
                        "student": student.to_dict()}), 201


@app.get("/students")
def get_all_students():
    with SessionLocal() as db:
        return jsonify([s.to_dict() for s in db.query(Student).order_by(Student.id)])


@app.get("/students/<int:student_id>")
def get_student(student_id):
    with SessionLocal() as db:
        student = db.get(Student, student_id)
        return jsonify(student.to_dict()) if student else error("Student not found", 404)


@app.put("/students/<int:student_id>")
def update_student(student_id):
    data, message = read_student()
    if message:
        return error(message, 422)
    with SessionLocal() as db:
        student = db.get(Student, student_id)
        if not student:
            return error("Student not found", 404)
        for key, value in data.items():
            setattr(student, key, value)
        db.commit()
        return jsonify({"message": "Student updated successfully",
                        "student": student.to_dict()})


@app.delete("/students/<int:student_id>")
def delete_student(student_id):
    with SessionLocal() as db:
        student = db.get(Student, student_id)
        if not student:
            return error("Student not found", 404)
        db.delete(student)
        db.commit()
        return jsonify({"message": "Student deleted successfully"})


if __name__ == "__main__":
    app.run(port=5000, debug=True)
