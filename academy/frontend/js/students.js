const FIELDS = [
  ["name", "Name"], ["address", "Address"], ["phone", "Phone"],
  ["parent_phone", "Parent Phone"], ["attendance", "Attendance note"],
  ["fees", "Fees note"], ["results", "Results"], ["notes", "Private notes (hidden from student)"]
];
let classes = [], columns = [], students = [], logins = {};

async function load() {
  classes = await api("/api/classes");
  columns = await api("/api/columns");
  students = await api("/api/students");
  logins = await api("/api/student-logins");
  document.getElementById("newClass").innerHTML = '<option value="">No class</option>' + classOptions("");
  draw();
}

function classOptions(selected) {
  return classes.map(c =>
    `<option value="${c.id}" ${c.id == selected ? "selected" : ""}>${esc(c.name)} ${esc(c.section)}</option>`).join("");
}

function draw() {
  const search = document.getElementById("search").value.toLowerCase();
  let html = "<tr><th>Class</th>";
  FIELDS.forEach(f => html += `<th>${f[1]}</th>`);
  columns.forEach(c => html += `<th>${esc(c.name)} <small>(${c.visible ? "visible" : "hidden"})</small>
    <button onclick="toggleColumn(${c.id})">show/hide</button>
    <button onclick="deleteColumn(${c.id})">x</button></th>`);
  html += "<th>Student login</th><th>Actions</th></tr>";

  students.filter(s => s.name.toLowerCase().includes(search)).forEach(s => {
    html += `<tr id="row${s.id}"><td><select data-f="class_id"><option value="">None</option>${classOptions(s.class_id)}</select></td>`;
    FIELDS.forEach(f => html += `<td><input data-f="${f[0]}" value="${esc(s[f[0]])}"></td>`);
    columns.forEach(c => html += `<td><input data-c="${c.id}" value="${esc(s.extra[c.id])}"></td>`);
    html += `<td><input id="user${s.id}" placeholder="Username" value="${esc(logins[s.id])}">
      <input id="pass${s.id}" type="password" placeholder="Password">
      <button onclick="setLogin(${s.id})">Set login</button>
      <button onclick="removeLogin(${s.id})">Remove</button></td>
      <td><button onclick="saveStudent(${s.id})">Save</button>
      <button onclick="deleteStudent(${s.id})">Delete</button></td></tr>`;
  });
  document.getElementById("table").innerHTML = html;
}

async function addStudent() {
  const result = await api("/api/students", "POST", {
    name: document.getElementById("newName").value, class_id: document.getElementById("newClass").value });
  if (result.error) return alert(result.error);
  document.getElementById("newName").value = "";
  load();
}

async function saveStudent(id) {
  const data = { extra: {} };
  document.querySelectorAll(`#row${id} [data-f]`).forEach(e => data[e.dataset.f] = e.value);
  document.querySelectorAll(`#row${id} [data-c]`).forEach(e => data.extra[e.dataset.c] = e.value);
  const result = await api("/api/students/" + id, "PUT", data);
  alert(result.error || "Saved");
}

async function deleteStudent(id) {
  if (confirm("Delete this student and their attendance, fees and login?")) {
    await api("/api/students/" + id, "DELETE");
    load();
  }
}

async function setLogin(id) {
  const result = await api(`/api/students/${id}/login`, "POST", {
    username: document.getElementById("user" + id).value,
    password: document.getElementById("pass" + id).value });
  alert(result.error || "Login saved");
  if (!result.error) load();
}

async function removeLogin(id) {
  await api(`/api/students/${id}/login`, "DELETE");
  load();
}

async function addColumn() {
  const result = await api("/api/columns", "POST", {
    name: document.getElementById("newColumn").value, visible: document.getElementById("newVisible").checked });
  if (result.error) return alert(result.error);
  document.getElementById("newColumn").value = "";
  load();
}

async function toggleColumn(id) { await api(`/api/columns/${id}/visible`, "PUT"); load(); }

async function deleteColumn(id) {
  if (confirm("Delete this column and all its data?")) { await api("/api/columns/" + id, "DELETE"); load(); }
}

load();
