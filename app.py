from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3

app = Flask(__name__)
app.secret_key = "supersecretkey"  # for flash messages

DATABASE = "students.db"

# Initialize Database
def init_db():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            roll TEXT NOT NULL UNIQUE,
            class TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

# Home Page
@app.route("/")
def index():
    return render_template("index.html")

# View Students
@app.route("/students")
def view_students():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()
    conn.close()
    return render_template("view_students.html", students=students)

# Add Student
@app.route("/add", methods=["GET", "POST"])
def add_student():
    if request.method == "POST":
        name = request.form["name"].strip()
        roll = request.form["roll"].strip()
        student_class = request.form["class"].strip()

        if not name or not roll or not student_class:
            flash("All fields are required!", "error")
            return redirect(url_for("add_student"))

        try:
            conn = sqlite3.connect(DATABASE)
            cursor = conn.cursor()
            cursor.execute("INSERT INTO students (name, roll, class) VALUES (?, ?, ?)",
                           (name, roll, student_class))
            conn.commit()
            conn.close()
            flash("Student added successfully!", "success")
            return redirect(url_for("view_students"))
        except sqlite3.IntegrityError:
            flash("Roll number must be unique!", "error")
            return redirect(url_for("add_student"))

    return render_template("add_student.html")

# Edit Student
@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_student(id):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM students WHERE id=?", (id,))
    student = cursor.fetchone()
    conn.close()

    if not student:
        flash("Student not found!", "error")
        return redirect(url_for("view_students"))

    if request.method == "POST":
        name = request.form["name"].strip()
        roll = request.form["roll"].strip()
        student_class = request.form["class"].strip()

        if not name or not roll or not student_class:
            flash("All fields are required!", "error")
            return redirect(url_for("edit_student", id=id))

        try:
            conn = sqlite3.connect(DATABASE)
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE students SET name=?, roll=?, class=? WHERE id=?
            """, (name, roll, student_class, id))
            conn.commit()
            conn.close()
            flash("Student updated successfully!", "success")
            return redirect(url_for("view_students"))
        except sqlite3.IntegrityError:
            flash("Roll number must be unique!", "error")
            return redirect(url_for("edit_student", id=id))

    return render_template("edit_student.html", student=student)

# Delete Student
@app.route("/delete/<int:id>")
def delete_student(id):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM students WHERE id=?", (id,))
    conn.commit()
    conn.close()
    flash("Student deleted successfully!", "success")
    return redirect(url_for("view_students"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
