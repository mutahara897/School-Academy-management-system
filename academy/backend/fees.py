import datetime
from flask import Blueprint, request, jsonify
from auth import teacher_required
from database import query, execute

bp = Blueprint("fees", __name__)


@bp.get("/api/fees")
@teacher_required
def list_fees():
    return jsonify(query("SELECT f.*, s.name FROM fee_records f "
                         "JOIN students s ON s.id = f.student_id ORDER BY f.id DESC"))


@bp.post("/api/fees")
@teacher_required
def add_fee():
    d = request.json or {}
    try:
        amount = float(d.get("amount"))
    except (TypeError, ValueError):
        return jsonify({"error": "Amount must be a number"}), 400
    status = "Paid" if d.get("status") == "Paid" else "Unpaid"
    paid_date = datetime.date.today().isoformat() if status == "Paid" else ""
    new_id = execute("INSERT INTO fee_records (student_id, month, amount, status, paid_date) VALUES (?,?,?,?,?)",
                     (d.get("student_id"), d.get("month", ""), amount, status, paid_date))
    return jsonify({"id": new_id})


@bp.put("/api/fees/<int:fid>/paid")
@teacher_required
def mark_paid(fid):
    execute("UPDATE fee_records SET status='Paid', paid_date=? WHERE id=?",
            (datetime.date.today().isoformat(), fid))
    return jsonify({"ok": True})


@bp.delete("/api/fees/<int:fid>")
@teacher_required
def delete_fee(fid):
    execute("DELETE FROM fee_records WHERE id=?", (fid,))
    return jsonify({"ok": True})
