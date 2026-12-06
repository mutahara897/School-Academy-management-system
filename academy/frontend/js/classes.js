async function load() {
  const classes = await api("/api/classes");
  let html = "<tr><th>Class</th><th>Section</th><th>Action</th></tr>";
  classes.forEach(c => html += `<tr><td>${esc(c.name)}</td><td>${esc(c.section)}</td>
    <td><button onclick="deleteClass(${c.id})">Delete</button></td></tr>`);
  document.getElementById("table").innerHTML = html;
}

async function addClass() {
  const result = await api("/api/classes", "POST", {
    name: document.getElementById("className").value,
    section: document.getElementById("classSection").value });
  if (result.error) return alert(result.error);
  document.getElementById("className").value = "";
  document.getElementById("classSection").value = "";
  load();
}

async function deleteClass(id) {
  if (confirm("Delete class with its schedule, groups and files?")) {
    await api("/api/classes/" + id, "DELETE");
    load();
  }
}

load();
