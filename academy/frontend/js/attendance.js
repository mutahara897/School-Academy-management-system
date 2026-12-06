const classSelect = document.getElementById("classSelect");
const dateInput = document.getElementById("date");
dateInput.value = new Date().toLocaleDateString("en-CA");  // today as YYYY-MM-DD
const STATUS = ["Present", "Absent", "Late", "Leave"];

async function load() {
  if (!classSelect.value) return;
  const rows = await api(`/api/attendance?class_id=${classSelect.value}&date=${dateInput.value}`);
  let html = "<tr><th>Student</th><th>Status</th></tr>";
  rows.forEach(r => html += `<tr><td>${esc(r.name)}</td><td><select data-id="${r.student_id}">
    <option value="">Not marked</option>
    ${STATUS.map(s => `<option ${r.status === s ? "selected" : ""}>${s}</option>`).join("")}</select></td></tr>`);
  document.getElementById("table").innerHTML = html;

  const sum = await api("/api/attendance/summary?class_id=" + classSelect.value);
  let h2 = "<tr><th>Student</th><th>Days marked</th><th>Present</th><th>Percentage</th></tr>";
  sum.forEach(s => h2 += `<tr><td>${esc(s.name)}</td><td>${s.total}</td><td>${s.present}</td>
    <td>${s.total ? Math.round(s.present * 100 / s.total) + "%" : "-"}</td></tr>`);
  document.getElementById("summary").innerHTML = h2;
}

function markAll() {
  document.querySelectorAll("#table select").forEach(s => s.value = "Present");
}

async function save() {
  const records = [];
  document.querySelectorAll("#table select").forEach(s => {
    if (s.value) records.push({ student_id: s.dataset.id, status: s.value });
  });
  await api("/api/attendance", "POST", { date: dateInput.value, records: records });
  alert("Attendance saved");
  load();
}

loadClassDropdown("classSelect").then(load);
