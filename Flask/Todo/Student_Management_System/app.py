"""Compatibility entry point. Run `python server.py` for this project."""
from server import app, initialize_database

if __name__ == "__main__":
    initialize_database()
    print("Student Management System: http://127.0.0.1:5000")
    app.run(host="127.0.0.1", port=5000, debug=True)
