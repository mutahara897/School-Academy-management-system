import datetime
from flask import Blueprint, request, jsonify
from auth import teacher_required
from database import query, execute

bp = Blueprint("announcements", __name__)


@bp.get("/api/announcements")
@teacher_required
def list_announcements():
    return jsonify(query("SELECT a.*, c.name AS cname, c.section AS csection FROM announcements a "
                         "LEFT JOIN classes c ON c.id = a.class_id ORDER BY a.id DESC"))


@bp.post("/api/announcements")
@teacher_required
def add_announcement():
    d = request.json or {}
    if not d.get("title", "").strip():
        return jsonify({"error": "Title is required"}), 400
    new_id = execute("INSERT INTO announcements (class_id, title, message, date) VALUES (?,?,?,?)",
                     (d.get("class_id") or None, d["title"], d.get("message", ""), datetime.date.today().isoformat()))
    return jsonify({"id": new_id})


@bp.delete("/api/announcements/<int:aid>")
@teacher_required
def delete_announcement(aid):
    execute("DELETE FROM announcements WHERE id=?", (aid,))
    return jsonify({"ok": True})
