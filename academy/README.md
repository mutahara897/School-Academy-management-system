# Academy Management Platform

Python (Flask + SQLite) backend, plain HTML / CSS / JavaScript frontend.

## Run
    cd backend
    pip install -r requirements.txt
    python create_teacher.py admin 1234      # first teacher login (needed once)
    python app.py                            # open http://127.0.0.1:5000

Log in as **Teacher**, then create more teachers (Teachers page) and student logins (Students page).

## Who can do what
Teacher : everything (students, custom columns, attendance, fees, classes, schedule,
          groups + files, announcements, teacher accounts, CSV export).
Student : only their OWN record, attendance, fees, class schedule, announcements and
          the files of their own class. Cannot edit anything.
          Teacher's "Private notes" and hidden custom columns are never shown to students.

## Where are usernames / passwords stored?
backend/academy.db  ->  tables `teachers` and `student_logins`.
Passwords are saved as hashes (scrambled), never as plain text.

## Structure
backend/   app.py (start) config.py database.py auth.py (login, logout, change password)
           teachers.py students.py student_accounts.py classes.py schedule.py groups.py
           attendance.py fees.py announcements.py dashboard.py student_portal.py create_teacher.py
frontend/  login.html dashboard.html students.html attendance.html fees.html classes.html
           schedule.html groups.html announcements.html teachers.html account.html student.html
           css/style.css   js/ (one file per page + api.js and nav.js shared)
