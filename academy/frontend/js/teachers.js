async function load() {
  const teachers = await api("/api/teachers");
  let html = "<tr><th>Username</th><th>Action</th></tr>";
  teachers.forEach(t => html += `<tr><td>${esc(t.username)}</td>
    <td><button onclick="removeTeacher(${t.id})">Delete</button></td></tr>`);
  document.getElementById("table").innerHTML = html;
}

async function addTeacher() {
  const result = await api("/api/teachers", "POST", {
    username: document.getElementById("username").value,
    password: document.getElementById("password").value });
  if (result.error) return alert(result.error);
  document.getElementById("username").value = "";
  document.getElementById("password").value = "";
  load();
}

async function removeTeacher(id) {
  if (!confirm("Delete this teacher account?")) return;
  const result = await api("/api/teachers/" + id, "DELETE");
  if (result.error) alert(result.error);
  load();
}

load();
