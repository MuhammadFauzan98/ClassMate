# ClassMate – Student Attendance Management

ClassMate is a lightweight Flask web app for managing student attendance.  
It provides a simple dashboard to handle student enrollment, daily attendance, and individual reports.  
The backend runs on *SQLite*, making it easy to set up and run locally without extra dependencies.


## Features
- Enroll new students and update their details  
- Delete students along with their attendance history  
- Mark daily attendance in bulk for all students  
- View attendance percentage and absent dates for any student  
- Utility route to fix duplicate student names  


## Requirements
- Python 3.8 or newer  
- Flask (install with pip install -r requirements.txt)  
- SQLite (already included with Python)


## Setup Instructions

1. *Clone this repo*
   bash
   git clone <repo_url>
   cd ClassMate
   

2. *Set up a virtual environment (optional)*
   bash
   python -m venv venv
   source venv/bin/activate      # On Windows: venv\Scripts\activate
   

3. *Install dependencies*
   bash
   pip install -r requirements.txt
   

4. *Initialize the database*
   bash
   sqlite3 ClassMate.db 
   

5. *Run the app*
   bash
   python app.py
   

6. Open your browser at:
   
   http://127.0.0.1:5000/
   


## Application Routes

Here’s a quick reference to all the URLs available in ClassMate:

| Route | Method | Purpose |
|-------|--------|---------|
| / | GET | Redirects to the main Student List page. |
| /students | GET | Shows all students, sorted by ID. |
| /students/add | GET / POST | Form to add a new student. |
| /students/edit/<id> | GET / POST | Edit details of a student. |
| /students/delete/<id> | POST | Delete a student and their attendance history. |
| /attendance/mark | GET / POST | Bulk attendance entry for a chosen date. |
| /attendance/report/<id> | GET | Detailed attendance report for a student (percentage + absent dates). |
| /students/cleanup | GET | Utility route to clean duplicate student names. |

---

## Project Structure

ClassMate/
│── app.py             # Main Flask app
│── database.db        # SQLite database (created after setup)
│── schema.sql         # Schema + sample data
│── requirements.txt   # Python dependencies
│── templates/         # HTML templates
│── static/            # CSS/JS files
│── README.md          # Project documentation


---