
from flask import Flask, render_template, request, jsonify
import pymysql

app = Flask(__name__)

# MySQL Connection
def get_db_connection():
    return pymysql.connect(
        host="localhost",
        user="root",
        password="Prudhvi@4569",
        database="student_db",
        cursorclass=pymysql.cursors.DictCursor
    )

@app.route('/')
def index():
    return render_template('index.html', database='MySQL')

# GET and POST
@app.route('/students', methods=['GET', 'POST'])
def manage_students():

    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        if request.method == 'GET':

            cursor.execute("SELECT * FROM students")
            data = cursor.fetchall()

            return jsonify(data)

        data = request.get_json()

        cursor.execute("""
            INSERT INTO students (name, age, course, marks)
            VALUES (%s, %s, %s, %s)
        """, (
            data['name'],
            int(data['age']),
            data['course'],
            float(data['marks'])
        ))

        conn.commit()

        return jsonify({
            "message": "Student added successfully"
        }), 201

    finally:
        cursor.close()
        conn.close()

# UPDATE
@app.route('/students/<int:id>', methods=['PUT'])
def update_student(id):

    data = request.get_json()

    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            UPDATE students
            SET name=%s, age=%s, course=%s, marks=%s
            WHERE id=%s
        """, (
            data['name'],
            int(data['age']),
            data['course'],
            float(data['marks']),
            id
        ))

        conn.commit()

        cursor.execute("SELECT id FROM students WHERE id=%s", (id,))
        exists = cursor.fetchone()

        if not exists:
            return jsonify({"detail": "Student not found"}), 404

        return jsonify({"message": "Student updated successfully"})

    finally:
        cursor.close()
        conn.close()

# DELETE
@app.route('/students/<int:id>', methods=['DELETE'])
def delete_student(id):

    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            "DELETE FROM students WHERE id=%s", (id,)
        )

        deleted = cursor.rowcount
        conn.commit()

        if deleted == 0:
            return jsonify({"detail": "Student not found"}), 404

        return jsonify({"message": "Student deleted successfully"})

    finally:
        cursor.close()
        conn.close()

if __name__ == '__main__':
    app.run(port=5001, debug=True)