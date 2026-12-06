from flask import Blueprint, jsonify, session, send_from_directory
from auth import student_required
from database import query
from config import UPLOAD_FOLDER

bp = Blueprint("student_portal", __name__)


def my_class_id():
    rows = query("SELECT class_id FROM students WHERE id=?", (session["student_id"],))
    return rows[0]["class_id"] if rows else None


@bp.get("/api/my/profile")
@student_required
def profile():
    sid = session["student_id"]
    rows = query("SELECT * FROM students WHERE id=?", (sid,))
    if not rows:
        return jsonify({"error": "Student record not found"}), 404
    s = rows[0]
    s.pop("notes")  # teacher's private notes are never shown to students
    cls = query("SELECT name, section FROM classes WHERE id=?", (s["class_id"],))
    s["class_name"] = (cls[0]["name"] + " " + cls[0]["section"]) if cls else ""
    s["extra"] = query("SELECT c.name, v.value FROM custom_columns c JOIN student_values v "
                       "ON v.column_id = c.id WHERE v.student_id=? AND c.visible=1", (sid,))
    return jsonify(s)


@bp.get("/api/my/schedule")
@student_required
def my_schedule():
    return jsonify(query("SELECT * FROM schedule WHERE class_id=? ORDER BY day, start_time", (my_class_id(),)))


@bp.get("/api/my/attendance")
@student_required
def my_attendance():
    records = query("SELECT date, status FROM attendance_records WHERE student_id=? ORDER BY date DESC",
                    (session["student_id"],))
    present = sum(1 for r in records if r["status"] in ("Present", "Late"))
    return jsonify({"records": records[:60], "total": len(records), "present": present})


@bp.get("/api/my/fees")
@student_required
def my_fees():
    return jsonify(query("SELECT * FROM fee_records WHERE student_id=? ORDER BY id DESC", (session["student_id"],)))


@bp.get("/api/my/announcements")
@student_required
def my_announcements():
    return jsonify(query("SELECT title, message, date FROM announcements "
                         "WHERE class_id IS NULL OR class_id=? ORDER BY id DESC", (my_class_id(),)))


@bp.get("/api/my/files")
@student_required
def my_files():
    groups = query("SELECT * FROM groups WHERE class_id=?", (my_class_id(),))
    for g in groups:
        g["files"] = query("SELECT id, category, original_name FROM files WHERE group_id=?", (g["id"],))
    return jsonify(groups)


@bp.get("/api/my/files/<int:fid>")
@student_required
def download_my_file(fid):
    # a student may only download files that belong to their own class
    rows = query("SELECT f.* FROM files f JOIN groups g ON g.id = f.group_id "
                 "WHERE f.id=? AND g.class_id=?", (fid, my_class_id()))
    if not rows:
        return jsonify({"error": "Not allowed"}), 403
    return send_from_directory(UPLOAD_FOLDER, rows[0]["stored_name"],
                               as_attachment=True, download_name=rows[0]["original_name"])
