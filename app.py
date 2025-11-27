from flask import Flask, render_template, request, redirect, url_for, g
import sqlite3
from datetime import datetime

# --- Database Setup ---
DATABASE_NAME = 'ClassMate.db'

def get_db_connection():
    if 'db' not in g:
        g.db = sqlite3.connect(DATABASE_NAME)
        g.db.row_factory = sqlite3.Row
    return g.db

def close_db_connection(e=None):
    db = g.pop('db', None)
    if db is not None:
        db.close()

app = Flask(__name__)
app.teardown_appcontext(close_db_connection)

# --- Home ---
@app.route('/')
def home():
    return redirect(url_for('students'))

# --- Student List ---
@app.route('/students')
def students():
    conn = get_db_connection()
    students_list = conn.execute('SELECT * FROM students ORDER BY id ASC').fetchall()
    conn.close()
    return render_template('students.html', students=students_list)

# --- Add Student ---
@app.route('/students/add', methods=['GET', 'POST'])
def add_student():
    if request.method == 'POST':
        name = request.form['name']
        class_name = request.form['class_name']
        conn = get_db_connection()
        try:
            conn.execute('INSERT INTO students (name, class) VALUES (?, ?)', (name, class_name))
            conn.commit()
        except sqlite3.Error as e:
            print(f"Database error on adding student: {e}")
        finally:
            conn.close()
        return redirect(url_for('students'))

    action_url = url_for('add_student')
    return render_template('edit_student.html', student=None, title='Add New Student', action_url=action_url)

# --- Edit Student ---
@app.route('/students/edit/<int:student_id>', methods=['GET', 'POST'])
def edit_student(student_id):
    conn = get_db_connection()
    student = conn.execute('SELECT * FROM students WHERE id = ?', (student_id,)).fetchone()

    if student is None:
        conn.close()
        return "Student not found", 404

    if request.method == 'POST':
        name = request.form['name']
        class_name = request.form['class_name']
        try:
            conn.execute('UPDATE students SET name = ?, class = ? WHERE id = ?',
                         (name, class_name, student_id))
            conn.commit()
        except sqlite3.Error as e:
            print(f"Database error on editing student: {e}")
        finally:
            conn.close()
        return redirect(url_for('students'))

    conn.close()
    action_url = url_for('edit_student', student_id=student_id)
    return render_template('edit_student.html', student=student, title='Edit Student', action_url=action_url)

# --- Delete Student ---
@app.route('/students/delete/<int:student_id>', methods=['POST'])
def delete_student(student_id):
    conn = get_db_connection()
    try:
        conn.execute('DELETE FROM attendance WHERE student_id = ?', (student_id,))
        conn.execute('DELETE FROM students WHERE id = ?', (student_id,))
        conn.commit()
    except sqlite3.Error as e:
        print(f"Database error on deleting student: {e}")
    finally:
        conn.close()
    return redirect(url_for('students'))

# --- Cleanup Duplicates ---
@app.route('/students/cleanup')
def cleanup_students():
    conn = get_db_connection()
    try:
        conn.execute('''
            DELETE FROM students
            WHERE id NOT IN (
                SELECT MIN(id)
                FROM students
                GROUP BY name
            )
        ''')
        conn.commit()
        print("Duplicate student names removed.")
    except sqlite3.Error as e:
        print(f"Database error during cleanup: {e}")
    finally:
        conn.close()
    return redirect(url_for('students'))

# --- Mark Attendance ---
@app.route('/attendance/mark', methods=['GET', 'POST'])
def mark_attendance():
    conn = get_db_connection()
    if request.method == 'POST':
        date = request.form.get('date')
        existing_count = conn.execute('SELECT COUNT(*) FROM attendance WHERE date = ?', (date,)).fetchone()[0]
        if existing_count > 0:
            conn.execute('DELETE FROM attendance WHERE date = ?', (date,))

        students_list = conn.execute('SELECT id FROM students').fetchall()
        attendance_records = []
        for student in students_list:
            student_id = student['id']
            status = request.form.get(f'status_{student_id}')
            if status in ['Present', 'Absent']:
                attendance_records.append((student_id, date, status))
        if attendance_records:
            conn.executemany('INSERT INTO attendance (student_id, date, status) VALUES (?, ?, ?)', attendance_records)
            conn.commit()
        conn.close()
        return redirect(url_for('students'))

    students_list = conn.execute('SELECT id, name FROM students ORDER BY id ASC').fetchall()
    conn.close()
    today_date = datetime.now().strftime('%Y-%m-%d')
    return render_template('mark_attendance.html', students=students_list, today_date=today_date)

# --- Attendance Report ---
@app.route('/attendance/report/<int:student_id>')
def attendance_report(student_id):
    conn = get_db_connection()
    student = conn.execute('SELECT * FROM students WHERE id = ?', (student_id,)).fetchone()
    if not student:
        conn.close()
        return "Student not found", 404

    total_days = conn.execute('SELECT COUNT(DISTINCT date) FROM attendance WHERE student_id = ?', (student_id,)).fetchone()[0]
    present_days = conn.execute('SELECT COUNT(*) FROM attendance WHERE student_id = ? AND status = "Present"', (student_id,)).fetchone()[0]
    absent_dates = conn.execute('SELECT date FROM attendance WHERE student_id = ? AND status = "Absent" ORDER BY date DESC', (student_id,)).fetchall()

    conn.close()
    attendance_percent = (present_days / total_days * 100) if total_days > 0 else 0

    return render_template('attendance_report.html',
                           student=student,
                           attendance_percent=attendance_percent,
                           absent_dates=absent_dates)


if __name__ == '__main__':
    app.run(debug=True)
