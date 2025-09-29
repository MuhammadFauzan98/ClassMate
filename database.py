import sqlite3

DATABASE_NAME = 'ClassMate.db'

def get_db_connection():
    conn = sqlite3.connect(DATABASE_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    # Create students table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            class TEXT NOT NULL
        )
    ''')

    # Create attendance table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY,
            student_id INTEGER NOT NULL,
            date TEXT NOT NULL,
            status TEXT NOT NULL, -- "Present" or "Absent"
            UNIQUE (student_id, date), -- Ensure only one entry per student per day
            FOREIGN KEY (student_id) REFERENCES students (id)
        )
    ''')
    
    # Check if students table is empty before inserting sample data
    count = cursor.execute('SELECT COUNT(*) FROM students').fetchone()[0]
    if count == 0:
        sample_students = [
            ('Alice Johnson', '10th Grade'),
            ('Bob Smith', '10th Grade'),
            ('Charlie Brown', '10th Grade'),
            ('Diana Prince', '10th Grade'),
            ('Ethan Hunt', '10th Grade'),
        ]
        cursor.executemany('INSERT INTO students (name, class) VALUES (?, ?)', sample_students)
        print("Inserted sample student data.")

    conn.commit()
    conn.close()

if __name__ == '__main__':
    # This block allows you to run this file standalone to create/reset the database
    init_db()
    print("Database initialized or verified.")
