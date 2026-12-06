from flask import Blueprint, request, jsonify
from auth import teacher_required
from database import query, execute

bp = Blueprint("schedule", __name__)


@bp.get("/api/schedule/<int:class_id>")
@teacher_required
def list_schedule(class_id):
    return jsonify(query("SELECT * FROM schedule WHERE class_id=? ORDER BY day, start_time", (class_id,)))


@bp.post("/api/schedule")
@teacher_required
def add_schedule():
    d = request.json or {}
    new_id = execute("INSERT INTO schedule (class_id, day, start_time, end_time, subject) VALUES (?,?,?,?,?)",
                     (d.get("class_id"), d.get("day"), d.get("start_time"), d.get("end_time"), d.get("subject")))
    return jsonify({"id": new_id})


@bp.delete("/api/schedule/<int:sid>")
@teacher_required
def delete_schedule(sid):
    execute("DELETE FROM schedule WHERE id=?", (sid,))
    return jsonify({"ok": True})
