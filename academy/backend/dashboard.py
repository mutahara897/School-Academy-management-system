import datetime
from flask import Blueprint, jsonify
from auth import teacher_required
from database import query

bp = Blueprint("dashboard", __name__)


def count(sql, args=()):
    return query(sql, args)[0]["n"]


@bp.get("/api/dashboard")
@teacher_required
def dashboard():
    today = datetime.date.today().isoformat()
    return jsonify({
        "students": count("SELECT COUNT(*) AS n FROM students"),
        "classes": count("SELECT COUNT(*) AS n FROM classes"),
        "groups": count("SELECT COUNT(*) AS n FROM groups"),
        "files": count("SELECT COUNT(*) AS n FROM files"),
        "unpaid_fees": count("SELECT COUNT(*) AS n FROM fee_records WHERE status='Unpaid'"),
        "attendance_today": count("SELECT COUNT(*) AS n FROM attendance_records WHERE date=?", (today,)),
    })
