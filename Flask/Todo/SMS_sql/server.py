from flask import Flask, render_template, request, jsonify
import pymysql

app = Flask(__name__)

# ==============================
# MYSQL DATABASE CONFIGURATION
# ==============================

MYSQL_HOST = "localhost"
MYSQL_USER = "root"
MYSQL_PASSWORD = "Prudhvi@4569"
MYSQL_DATABASE = "student_db"
MYSQL_PORT = 3306


# ==============================
# DATABASE CONNECTION
# ==============================

def get_db_connection():
    return pymysql.connect(
        host=MYSQL_HOST,
        user=MYSQL_USER,
        password=MYSQL_PASSWORD,
        database=MYSQL_DATABASE,
        port=MYSQL_PORT,
        cursorclass=pymysql.cursors.DictCursor
    )


# ==============================
# CREATE DATABASE AND TABLE
# ==============================

def initialize_database():

    connection = pymysql.connect(
        host=MYSQL_HOST,
        user=MYSQL_USER,
        password=MYSQL_PASSWORD,
        port=MYSQL_PORT
    )

    with connection.cursor() as cursor:

        cursor.execute(
            f"CREATE DATABASE IF NOT EXISTS `{MYSQL_DATABASE}`"
        )

    connection.close()

    connection = get_db_connection()

    with connection.cursor() as cursor:

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                age INT NOT NULL,
                course VARCHAR(100) NOT NULL,
                marks FLOAT NOT NULL
            )
        """)

    connection.close()


# ==============================
# HOME PAGE - UI
# ==============================

@app.route("/")
def home():

    return render_template("index.html")


# ==============================
# ADD STUDENT
# ==============================

@app.route("/students", methods=["POST"])
def add_student():

    data = request.get_json()

    if not data:
        return jsonify({"error": "Invalid data"}), 400

    connection = get_db_connection()

    with connection.cursor() as cursor:

        sql = """
            INSERT INTO students (name, age, course, marks)
            VALUES (%s, %s, %s, %s)
        """

        cursor.execute(sql, (
            data["name"],
            data["age"],
            data["course"],
            data["marks"]
        ))

        connection.commit()

        student_id = cursor.lastrowid

    connection.close()

    return jsonify({
        "message": "Student added successfully",
        "id": student_id
    }), 201


# ==============================
# DISPLAY ALL STUDENTS
# ==============================

@app.route("/students", methods=["GET"])
def get_students():

    connection = get_db_connection()

    with connection.cursor() as cursor:

        cursor.execute("SELECT * FROM students ORDER BY id")

        students = cursor.fetchall()

    connection.close()

    return jsonify(students)


# ==============================
# GET SINGLE STUDENT
# ==============================

@app.route("/students/<int:id>", methods=["GET"])
def get_student(id):

    connection = get_db_connection()

    with connection.cursor() as cursor:

        cursor.execute(
            "SELECT * FROM students WHERE id = %s",
            (id,)
        )

        student = cursor.fetchone()

    connection.close()

    if student:
        return jsonify(student)

    return jsonify({"error": "Student not found"}), 404


# ==============================
# UPDATE STUDENT
# ==============================

@app.route("/students/<int:id>", methods=["PUT"])
def update_student(id):

    data = request.get_json()

    connection = get_db_connection()

    with connection.cursor() as cursor:

        sql = """
            UPDATE students
            SET name = %s,
                age = %s,
                course = %s,
                marks = %s
            WHERE id = %s
        """

        cursor.execute(sql, (
            data["name"],
            data["age"],
            data["course"],
            data["marks"],
            id
        ))

        connection.commit()

        updated = cursor.rowcount

    connection.close()

    if updated:
        return jsonify({"message": "Student updated successfully"})

    return jsonify({"error": "Student not found"}), 404


# ==============================
# DELETE STUDENT
# ==============================

@app.route("/students/<int:id>", methods=["DELETE"])
def delete_student(id):

    connection = get_db_connection()

    with connection.cursor() as cursor:

        cursor.execute(
            "DELETE FROM students WHERE id = %s",
            (id,)
        )

        connection.commit()

        deleted = cursor.rowcount

    connection.close()

    if deleted:
        return jsonify({"message": "Student deleted successfully"})

    return jsonify({"error": "Student not found"}), 404


# ==============================
# RUN SERVER
# ==============================

if __name__ == "__main__":

    initialize_database()

    print("Student Management System Started!")
    print("Database: MySQL")
    print("Server: http://127.0.0.1:5000")

    app.run(debug=True, port=5000)