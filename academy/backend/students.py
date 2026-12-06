import csv, io
from flask import Blueprint, request, jsonify, Response
from auth import teacher_required
from database import query, execute

bp = Blueprint("students", __name__)
FIELDS = ["name", "class_id", "address", "phone", "parent_phone",
          "attendance", "fees", "results", "notes"]


def save_extra(student_id, extra):
    for column_id, value in extra.items():
        execute("DELETE FROM student_values WHERE student_id=? AND column_id=?", (student_id, column_id))
        execute("INSERT INTO student_values VALUES (?,?,?)", (student_id, column_id, value))


@bp.get("/api/students")
@teacher_required
def list_students():
    students = query("SELECT * FROM students ORDER BY name")
    for s in students:
        rows = query("SELECT column_id, value FROM student_values WHERE student_id=?", (s["id"],))
        s["extra"] = {r["column_id"]: r["value"] for r in rows}
    return jsonify(students)


@bp.post("/api/students")
@teacher_required
def add_student():
    data = request.json or {}
    if not data.get("name", "").strip():
        return jsonify({"error": "Name is required"}), 400
    values = [(data.get(f) or None) if f == "class_id" else data.get(f, "") for f in FIELDS]
    sid = execute("INSERT INTO students (%s) VALUES (%s)" % (",".join(FIELDS), ",".join("?" * len(FIELDS))), values)
    save_extra(sid, data.get("extra", {}))
    return jsonify({"id": sid})


@bp.put("/api/students/<int:sid>")
@teacher_required
def update_student(sid):
    data = request.json or {}
    if "name" in data and not data["name"].strip():
        return jsonify({"error": "Name cannot be empty"}), 400
    for f in FIELDS:
        if f in data:
            value = (data[f] or None) if f == "class_id" else data[f]
            execute("UPDATE students SET %s=? WHERE id=?" % f, (value, sid))
    save_extra(sid, data.get("extra", {}))
    return jsonify({"ok": True})


@bp.delete("/api/students/<int:sid>")
@teacher_required
def delete_student(sid):
    for table in ("student_values", "student_logins", "attendance_records", "fee_records"):
        execute("DELETE FROM %s WHERE student_id=?" % table, (sid,))
    execute("DELETE FROM students WHERE id=?", (sid,))
    return jsonify({"ok": True})


@bp.get("/api/students/export")
@teacher_required
def export_students():
    columns = query("SELECT * FROM custom_columns")
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(["Name", "Class", "Address", "Phone", "Parent Phone", "Attendance note",
                     "Fees note", "Results", "Notes"] + [c["name"] for c in columns])
    for s in query("SELECT s.*, c.name AS cname, c.section AS csection FROM students s "
                   "LEFT JOIN classes c ON c.id = s.class_id ORDER BY s.name"):
        rows = query("SELECT column_id, value FROM student_values WHERE student_id=?", (s["id"],))
        extra = {r["column_id"]: r["value"] for r in rows}
        writer.writerow([s["name"], ((s["cname"] or "") + " " + (s["csection"] or "")).strip(), s["address"],
                         s["phone"], s["parent_phone"], s["attendance"], s["fees"], s["results"], s["notes"]]
                        + [extra.get(c["id"], "") for c in columns])
    return Response(out.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=students.csv"})


# ---- custom columns: teachers add as many as they like ----
@bp.get("/api/columns")
@teacher_required
def list_columns():
    return jsonify(query("SELECT * FROM custom_columns"))


@bp.post("/api/columns")
@teacher_required
def add_column():
    d = request.json or {}
    name = d.get("name", "").strip()
    if not name:
        return jsonify({"error": "Column name is required"}), 400
    return jsonify({"id": execute("INSERT INTO custom_columns (name, visible) VALUES (?,?)",
                                  (name, 1 if d.get("visible") else 0))})


@bp.put("/api/columns/<int:cid>/visible")
@teacher_required
def toggle_column(cid):
    execute("UPDATE custom_columns SET visible = 1 - COALESCE(visible, 0) WHERE id=?", (cid,))
    return jsonify({"ok": True})


@bp.delete("/api/columns/<int:cid>")
@teacher_required
def delete_column(cid):
    execute("DELETE FROM student_values WHERE column_id=?", (cid,))
    execute("DELETE FROM custom_columns WHERE id=?", (cid,))
    return jsonify({"ok": True})
