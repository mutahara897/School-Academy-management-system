import os, uuid
from flask import Blueprint, request, jsonify, send_from_directory
from werkzeug.utils import secure_filename
from auth import teacher_required
from database import query, execute
from config import UPLOAD_FOLDER, ALLOWED_FILES

bp = Blueprint("groups", __name__)


@bp.get("/api/groups/<int:class_id>")
@teacher_required
def list_groups(class_id):
    groups = query("SELECT * FROM groups WHERE class_id=?", (class_id,))
    for g in groups:
        g["files"] = query("SELECT * FROM files WHERE group_id=?", (g["id"],))
    return jsonify(groups)


@bp.post("/api/groups")
@teacher_required
def add_group():
    d = request.json or {}
    if not d.get("name"):
        return jsonify({"error": "Group name is required"}), 400
    return jsonify({"id": execute("INSERT INTO groups (class_id, name) VALUES (?,?)", (d.get("class_id"), d["name"]))})


@bp.delete("/api/groups/<int:gid>")
@teacher_required
def delete_group(gid):
    for f in query("SELECT stored_name FROM files WHERE group_id=?", (gid,)):
        path = os.path.join(UPLOAD_FOLDER, f["stored_name"])
        if os.path.exists(path):
            os.remove(path)
    execute("DELETE FROM files WHERE group_id=?", (gid,))
    execute("DELETE FROM groups WHERE id=?", (gid,))
    return jsonify({"ok": True})


@bp.post("/api/groups/<int:gid>/files")
@teacher_required
def upload_file(gid):
    file = request.files.get("file")
    if not file or file.filename == "":
        return jsonify({"error": "Choose a file"}), 400
    original = secure_filename(file.filename)
    if original.rsplit(".", 1)[-1].lower() not in ALLOWED_FILES:
        return jsonify({"error": "This file type is not allowed"}), 400
    stored = uuid.uuid4().hex + "_" + original
    file.save(os.path.join(UPLOAD_FOLDER, stored))
    execute("INSERT INTO files (group_id, category, original_name, stored_name) VALUES (?,?,?,?)",
            (gid, request.form.get("category", "Other"), original, stored))
    return jsonify({"ok": True})


@bp.get("/api/files/<int:fid>")
@teacher_required
def download_file(fid):
    rows = query("SELECT * FROM files WHERE id=?", (fid,))
    if not rows:
        return jsonify({"error": "Not found"}), 404
    return send_from_directory(UPLOAD_FOLDER, rows[0]["stored_name"],
                               as_attachment=True, download_name=rows[0]["original_name"])


@bp.delete("/api/files/<int:fid>")
@teacher_required
def delete_file(fid):
    rows = query("SELECT * FROM files WHERE id=?", (fid,))
    if rows:
        path = os.path.join(UPLOAD_FOLDER, rows[0]["stored_name"])
        if os.path.exists(path):
            os.remove(path)
        execute("DELETE FROM files WHERE id=?", (fid,))
    return jsonify({"ok": True})
