async function load() {
  const items = await api("/api/announcements");
  let html = "<tr><th>Date</th><th>To</th><th>Title</th><th>Message</th><th>Action</th></tr>";
  items.forEach(a => html += `<tr><td>${esc(a.date)}</td>
    <td>${a.cname ? esc(a.cname) + " " + esc(a.csection) : "All classes"}</td>
    <td>${esc(a.title)}</td><td>${esc(a.message)}</td>
    <td><button onclick="remove(${a.id})">Delete</button></td></tr>`);
  document.getElementById("table").innerHTML = html;
}

async function post() {
  const result = await api("/api/announcements", "POST", {
    class_id: document.getElementById("classSelect").value,
    title: document.getElementById("title").value,
    message: document.getElementById("message").value });
  if (result.error) return alert(result.error);
  document.getElementById("title").value = "";
  document.getElementById("message").value = "";
  load();
}

async function remove(id) { await api("/api/announcements/" + id, "DELETE"); load(); }

loadClassDropdown("classSelect", '<option value="">All classes</option>');
load();
