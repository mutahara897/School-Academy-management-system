async function load() {
  const d = await api("/api/dashboard");
  const items = [["Students", d.students], ["Classes", d.classes], ["Groups", d.groups],
                 ["Uploaded files", d.files], ["Unpaid fee records", d.unpaid_fees],
                 ["Attendance marked today", d.attendance_today]];
  document.getElementById("cards").innerHTML =
    items.map(i => `<div class="card"><b>${i[1]}</b>${i[0]}</div>`).join("");
}
load();
