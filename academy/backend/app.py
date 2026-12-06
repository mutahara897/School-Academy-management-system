import os
from flask import Flask
from config import SECRET_KEY, UPLOAD_FOLDER, FRONTEND_FOLDER, MAX_UPLOAD_MB
from database import create_tables
import auth, teachers, students, student_accounts, classes, schedule, groups
import attendance, fees, announcements, dashboard, student_portal

app = Flask(__name__, static_folder=FRONTEND_FOLDER, static_url_path="")
app.secret_key = SECRET_KEY
app.config["MAX_CONTENT_LENGTH"] = MAX_UPLOAD_MB * 1024 * 1024
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

for module in (auth, teachers, students, student_accounts, classes, schedule, groups,
               attendance, fees, announcements, dashboard, student_portal):
    app.register_blueprint(module.bp)


@app.get("/")
def home():
    return app.send_static_file("login.html")


# the database and upload folder are created when the server starts
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
create_tables()

if __name__ == "__main__":
    app.run(debug=True)
