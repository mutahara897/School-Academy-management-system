import time
from functools import wraps
from flask import Blueprint, request, session, jsonify
from werkzeug.security import check_password_hash, generate_password_hash
from database import query, execute

bp = Blueprint("auth", __name__)
failed = {}  # wrong-password counter: key -> (count, last time)


def teacher_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if session.get("role") != "teacher":
            return jsonify({"error": "Teacher login required"}), 401
        return f(*args, **kwargs)
    return wrapper


def student_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if session.get("role") != "student":
            return jsonify({"error": "Student login required"}), 401
        return f(*args, **kwargs)
    return wrapper


@bp.post("/api/login")
def login():
    d = request.json or {}
    role = "student" if d.get("role") == "student" else "teacher"
    username = d.get("username", "").strip()

    # block after 5 wrong tries for 5 minutes
    key = str(request.remote_addr) + username
    count, last = failed.get(key, (0, 0))
    if time.time() - last > 300:
        count = 0
    if count >= 5:
        return jsonify({"error": "Too many wrong attempts. Try again in 5 minutes."}), 429

    if role == "student":
        rows = query("SELECT student_id, password FROM student_logins WHERE username=?", (username,))
    else:
        rows = query("SELECT id, password FROM teachers WHERE username=?", (username,))

    if rows and check_password_hash(rows[0]["password"], d.get("password", "")):
        failed.pop(key, None)
        session.clear()
        session["role"] = role
        session["username"] = username
        if role == "student":
            session["student_id"] = rows[0]["student_id"]
        return jsonify({"ok": True, "role": role})

    failed[key] = (count + 1, time.time())
    return jsonify({"error": "Wrong username or password"}), 401


@bp.post("/api/logout")
def logout():
    session.clear()
    return jsonify({"ok": True})


@bp.get("/api/me")
def me():
    if "role" not in session:
        return jsonify({"error": "Login required"}), 401
    return jsonify({"role": session["role"], "username": session["username"]})


@bp.post("/api/change-password")
def change_password():
    if "role" not in session:
        return jsonify({"error": "Login required"}), 401
    d = request.json or {}
    table = "teachers" if session["role"] == "teacher" else "student_logins"
    rows = query("SELECT password FROM %s WHERE username=?" % table, (session["username"],))
    if not rows or not check_password_hash(rows[0]["password"], d.get("old_password", "")):
        return jsonify({"error": "Old password is wrong"}), 400
    if len(d.get("new_password", "")) < 4:
        return jsonify({"error": "New password must be at least 4 characters"}), 400
    execute("UPDATE %s SET password=? WHERE username=?" % table,
            (generate_password_hash(d["new_password"]), session["username"]))
    return jsonify({"ok": True})
