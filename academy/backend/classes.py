from flask import Blueprint, request, jsonify
from auth import teacher_required
from database import query, execute

bp = Blueprint("classes", __name__)


@bp.get("/api/classes")
@teacher_required
def list_classes():
    return jsonify(query("SELECT * FROM classes"))


@bp.post("/api/classes")
@teacher_required
def add_class():
    data = request.json or {}
    if not data.get("name"):
        return jsonify({"error": "Class name is required"}), 400
    return jsonify({"id": execute("INSERT INTO classes (name, section) VALUES (?,?)",
                                  (data["name"], data.get("section", "")))})


@bp.delete("/api/classes/<int:cid>")
@teacher_required
def delete_class(cid):
    for g in query("SELECT id FROM groups WHERE class_id=?", (cid,)):
        execute("DELETE FROM files WHERE group_id=?", (g["id"],))
    execute("DELETE FROM groups WHERE class_id=?", (cid,))
    execute("DELETE FROM schedule WHERE class_id=?", (cid,))
    execute("UPDATE students SET class_id=NULL WHERE class_id=?", (cid,))
    execute("DELETE FROM classes WHERE id=?", (cid,))
    return jsonify({"ok": True})
