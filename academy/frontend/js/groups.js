const classSelect = document.getElementById("classSelect");

async function load() {
  if (!classSelect.value) return;
  const groups = await api("/api/groups/" + classSelect.value);
  let html = "";
  groups.forEach(g => {
    html += `<div class="box"><h3>${esc(g.name)} <button onclick="deleteGroup(${g.id})">Delete group</button></h3>
      <select id="cat${g.id}"><option>Test Result</option><option>Test Series</option>
        <option>Syllabus</option><option>Other</option></select>
      <input type="file" id="file${g.id}">
      <button onclick="upload(${g.id})">Upload</button><ul>`;
    g.files.forEach(f => html += `<li>[${esc(f.category)}] <a href="/api/files/${f.id}">${esc(f.original_name)}</a>
      <button onclick="deleteFile(${f.id})">x</button></li>`);
    html += "</ul></div>";
  });
  document.getElementById("groups").innerHTML = html;
}

async function addGroup() {
  const result = await api("/api/groups", "POST", {
    class_id: classSelect.value, name: document.getElementById("groupName").value });
  if (result.error) return alert(result.error);
  document.getElementById("groupName").value = "";
  load();
}

async function deleteGroup(id) {
  if (confirm("Delete group and its files?")) { await api("/api/groups/" + id, "DELETE"); load(); }
}

async function upload(id) {
  const form = new FormData();
  form.append("file", document.getElementById("file" + id).files[0]);
  form.append("category", document.getElementById("cat" + id).value);
  const response = await fetch(`/api/groups/${id}/files`, { method: "POST", body: form });
  if (response.status === 413) return alert("File is too big (max 20 MB)");
  const result = await response.json();
  if (result.error) return alert(result.error);
  load();
}

async function deleteFile(id) { await api("/api/files/" + id, "DELETE"); load(); }

loadClassDropdown("classSelect").then(load);
