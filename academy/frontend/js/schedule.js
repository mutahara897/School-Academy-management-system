const classSelect = document.getElementById("classSelect");

async function load() {
  if (!classSelect.value) return;
  const items = await api("/api/schedule/" + classSelect.value);
  let html = "<tr><th>Day</th><th>Start</th><th>End</th><th>Subject</th><th>Action</th></tr>";
  items.forEach(i => html += `<tr><td>${esc(i.day)}</td><td>${esc(i.start_time)}</td><td>${esc(i.end_time)}</td>
    <td>${esc(i.subject)}</td><td><button onclick="removeItem(${i.id})">Delete</button></td></tr>`);
  document.getElementById("table").innerHTML = html;
}

async function addSchedule() {
  await api("/api/schedule", "POST", {
    class_id: classSelect.value,
    day: document.getElementById("day").value,
    start_time: document.getElementById("start").value,
    end_time: document.getElementById("end").value,
    subject: document.getElementById("subject").value });
  document.getElementById("subject").value = "";
  load();
}

async function removeItem(id) { await api("/api/schedule/" + id, "DELETE"); load(); }

loadClassDropdown("classSelect").then(load);
