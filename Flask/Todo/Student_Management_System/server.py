from flask import Flask, render_template, request, jsonify, redirect, url_for, session, flash
import pymysql
from pymysql.cursors import DictCursor

app = Flask(__name__)
app.secret_key = "change-this-secret-key-before-deployment"

# Demo administrator credentials. Change these before using the app publicly.
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"

# Update these values if your local MySQL settings are different.
MYSQL_HOST = "localhost"
MYSQL_USER = "root"
MYSQL_PASSWORD = "Prudhvi@4569"
MYSQL_DATABASE = "student_db"
MYSQL_PORT = 3306


def get_server_connection():
    """Connect to MySQL server before the application database exists."""
    return pymysql.connect(
        host=MYSQL_HOST,
        user=MYSQL_USER,
        password=MYSQL_PASSWORD,
        port=MYSQL_PORT,
        cursorclass=DictCursor,
        autocommit=True
    )


def get_db_connection():
    return pymysql.connect(
        host=MYSQL_HOST,
        user=MYSQL_USER,
        password=MYSQL_PASSWORD,
        database=MYSQL_DATABASE,
        port=MYSQL_PORT,
        cursorclass=DictCursor,
        charset="utf8mb4"
    )


def initialize_database():
    """Create the database/table and safely add fields to an older table."""
    connection = get_server_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                f"CREATE DATABASE IF NOT EXISTS `{MYSQL_DATABASE}` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
    finally:
        connection.close()

    connection = get_db_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS students (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(100) NOT NULL,
                    age INT NOT NULL,
                    course VARCHAR(100) NOT NULL,
                    email VARCHAR(150) NULL,
                    phone VARCHAR(25) NULL,
                    address VARCHAR(255) NULL,
                    marks FLOAT NULL DEFAULT NULL
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """)

            # Keep existing student records and upgrade the older table structure.
            cursor.execute("SHOW COLUMNS FROM students")
            existing_columns = {row["Field"] for row in cursor.fetchall()}

            migrations = {
                "email": "ALTER TABLE students ADD COLUMN email VARCHAR(150) NULL",
                "phone": "ALTER TABLE students ADD COLUMN phone VARCHAR(25) NULL",
                "address": "ALTER TABLE students ADD COLUMN address VARCHAR(255) NULL",
            }
            for column, statement in migrations.items():
                if column not in existing_columns:
                    cursor.execute(statement)

            # Marks is retained only for compatibility with older databases.
            # It is no longer shown or requested by this application.
            if "marks" in existing_columns:
                cursor.execute(
                    "ALTER TABLE students MODIFY COLUMN marks FLOAT NULL DEFAULT NULL"
                )
    finally:
        connection.close()


def login_required_page():
    return "username" in session


@app.route("/login", methods=["GET", "POST"])
def login():
    if login_required_page():
        return redirect(url_for("pages"))
    error = None
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session.clear()
            session["username"] = username
            return redirect(url_for("pages"))
        error = "Invalid username or password. Please try again."
    return render_template("login.html", error=error)


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/")
@app.route("/home")
@app.route("/add-student")
@app.route("/view-students")
@app.route("/dashboard")
def pages():
    if not login_required_page():
        return redirect(url_for("login"))
    return render_template("index.html", username=session.get("username", "Admin"))


def login_required_api():
    if not login_required_page():
        return jsonify({"error": "Please log in to continue."}), 401
    return None


@app.route("/students", methods=["GET"])
def get_students():
    auth_error = login_required_api()
    if auth_error:
        return auth_error
    connection = get_db_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT id, name, age, course, email, phone, address
                FROM students
                ORDER BY id DESC
            """)
            return jsonify(cursor.fetchall())
    finally:
        connection.close()


@app.route("/students", methods=["POST"])
def add_student():
    auth_error = login_required_api()
    if auth_error:
        return auth_error
    data = request.get_json(silent=True) or {}
    error = validate_student(data)
    if error:
        return jsonify({"error": error}), 400

    connection = get_db_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute("""
                INSERT INTO students (name, age, course, email, phone, address)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (
                data["name"].strip(),
                int(data["age"]),
                data["course"].strip(),
                optional_value(data.get("email")),
                optional_value(data.get("phone")),
                optional_value(data.get("address"))
            ))
            student_id = cursor.lastrowid
            connection.commit()
        return jsonify({
            "message": "Student added successfully",
            "id": student_id
        }), 201
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


@app.route("/students/<int:student_id>", methods=["GET"])
def get_student(student_id):
    auth_error = login_required_api()
    if auth_error:
        return auth_error
    connection = get_db_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT id, name, age, course, email, phone, address
                FROM students WHERE id = %s
            """, (student_id,))
            student = cursor.fetchone()
        if not student:
            return jsonify({"error": "Student not found"}), 404
        return jsonify(student)
    finally:
        connection.close()


@app.route("/students/<int:student_id>", methods=["PUT"])
def update_student(student_id):
    auth_error = login_required_api()
    if auth_error:
        return auth_error
    data = request.get_json(silent=True) or {}
    error = validate_student(data)
    if error:
        return jsonify({"error": error}), 400

    connection = get_db_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute("""
                UPDATE students
                SET name=%s, age=%s, course=%s, email=%s, phone=%s, address=%s
                WHERE id=%s
            """, (
                data["name"].strip(),
                int(data["age"]),
                data["course"].strip(),
                optional_value(data.get("email")),
                optional_value(data.get("phone")),
                optional_value(data.get("address")),
                student_id
            ))
            connection.commit()
            updated = cursor.rowcount
            if not updated:
                cursor.execute("SELECT id FROM students WHERE id=%s", (student_id,))
                updated = cursor.fetchone() is not None
        if not updated:
            return jsonify({"error": "Student not found"}), 404
        return jsonify({"message": "Student updated successfully"})
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


@app.route("/students/<int:student_id>", methods=["DELETE"])
def delete_student(student_id):
    auth_error = login_required_api()
    if auth_error:
        return auth_error
    connection = get_db_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute("DELETE FROM students WHERE id=%s", (student_id,))
            deleted = cursor.rowcount
            connection.commit()
        if not deleted:
            return jsonify({"error": "Student not found"}), 404
        return jsonify({"message": "Student deleted successfully"})
    finally:
        connection.close()


def optional_value(value):
    value = (value or "").strip()
    return value or None


def validate_student(data):
    name = data.get("name")
    course = data.get("course")
    age = data.get("age")

    if not isinstance(name, str) or not name.strip():
        return "Please enter the student's name."
    if len(name.strip()) > 100:
        return "Student name must be 100 characters or fewer."
    if not isinstance(course, str) or not course.strip():
        return "Please enter the course."
    if len(course.strip()) > 100:
        return "Course must be 100 characters or fewer."
    try:
        age_number = int(age)
    except (TypeError, ValueError):
        return "Please enter a valid age."
    if age_number < 1 or age_number > 150:
        return "Age must be between 1 and 150."
    email = data.get("email") or ""
    if email and ("@" not in email or "." not in email.split("@")[-1]):
        return "Please enter a valid email address."
    return None


if __name__ == "__main__":
    try:
        initialize_database()
        print("Student Management System started successfully.")
        print("Open: http://127.0.0.1:5000")
        app.run(host="127.0.0.1", port=5000, debug=True)
    except pymysql.MySQLError as error:
        print("\nMySQL connection/setup failed.")
        print("Check that MySQL is running and the username/password are correct.")
        print(f"Details: {error}")
