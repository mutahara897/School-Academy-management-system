from flask import Blueprint, request, jsonify
from auth import teacher_required
from database import query, execute

bp = Blueprint("attendance", __name__)


@bp.get("/api/attendance")
@teacher_required
def get_attendance():
    return jsonify(query(
        "SELECT s.id AS student_id, s.name, a.status FROM students s "
        "LEFT JOIN attendance_records a ON a.student_id = s.id AND a.date = ? "
        "WHERE s.class_id = ? ORDER BY s.name",
        (request.args.get("date"), request.args.get("class_id"))))


@bp.post("/api/attendance")
@teacher_required
def save_attendance():
    d = request.json or {}
    for r in d.get("records", []):
        execute("DELETE FROM attendance_records WHERE student_id=? AND date=?", (r["student_id"], d["date"]))
        execute("INSERT INTO attendance_records VALUES (?,?,?)", (r["student_id"], d["date"], r["status"]))
    return jsonify({"ok": True})


@bp.get("/api/attendance/summary")
@teacher_required
def summary():
    return jsonify(query(
        "SELECT s.name, COUNT(a.date) AS total, "
        "COALESCE(SUM(a.status IN ('Present','Late')), 0) AS present "
        "FROM students s LEFT JOIN attendance_records a ON a.student_id = s.id "
        "WHERE s.class_id = ? GROUP BY s.id ORDER BY s.name", (request.args.get("class_id"),)))
