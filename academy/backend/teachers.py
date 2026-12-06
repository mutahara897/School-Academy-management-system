import sqlite3
from flask import Blueprint, request, jsonify, session
from werkzeug.security import generate_password_hash
from auth import teacher_required
from database import query, execute

bp = Blueprint("teachers", __name__)


@bp.get("/api/teachers")
@teacher_required
def list_teachers():
    return jsonify(query("SELECT id, username FROM teachers"))


@bp.post("/api/teachers")
@teacher_required
def add_teacher():
    d = request.json or {}
    username, password = d.get("username", "").strip(), d.get("password", "")
    if not username or len(password) < 4:
        return jsonify({"error": "Username needed and password must be at least 4 characters"}), 400
    try:
        execute("INSERT INTO teachers (username, password) VALUES (?,?)",
                (username, generate_password_hash(password)))
    except sqlite3.IntegrityError:
        return jsonify({"error": "This username is already taken"}), 400
    return jsonify({"ok": True})


@bp.delete("/api/teachers/<int:tid>")
@teacher_required
def delete_teacher(tid):
    rows = query("SELECT username FROM teachers WHERE id=?", (tid,))
    if rows and rows[0]["username"] == session["username"]:
        return jsonify({"error": "You cannot delete your own account"}), 400
    execute("DELETE FROM teachers WHERE id=?", (tid,))
    return jsonify({"ok": True})
