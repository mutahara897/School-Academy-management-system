import sqlite3
from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash
from auth import teacher_required
from database import query, execute

bp = Blueprint("student_accounts", __name__)


@bp.get("/api/student-logins")
@teacher_required
def list_logins():
    return jsonify({r["student_id"]: r["username"] for r in query("SELECT * FROM student_logins")})


@bp.post("/api/students/<int:sid>/login")
@teacher_required
def set_login(sid):
    d = request.json or {}
    username, password = d.get("username", "").strip(), d.get("password", "")
    if not username:
        return jsonify({"error": "Username is required"}), 400
    if password and len(password) < 4:
        return jsonify({"error": "Password must be at least 4 characters"}), 400
    try:
        if query("SELECT 1 FROM student_logins WHERE student_id=?", (sid,)):
            execute("UPDATE student_logins SET username=? WHERE student_id=?", (username, sid))
            if password:
                execute("UPDATE student_logins SET password=? WHERE student_id=?",
                        (generate_password_hash(password), sid))
        else:
            if not password:
                return jsonify({"error": "Password is required for a new login"}), 400
            execute("INSERT INTO student_logins VALUES (?,?,?)", (sid, username, generate_password_hash(password)))
    except sqlite3.IntegrityError:
        return jsonify({"error": "This username is already taken"}), 400
    return jsonify({"ok": True})


@bp.delete("/api/students/<int:sid>/login")
@teacher_required
def remove_login(sid):
    execute("DELETE FROM student_logins WHERE student_id=?", (sid,))
    return jsonify({"ok": True})
