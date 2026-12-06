async function load() {
  const students = await api("/api/students");
  document.getElementById("student").innerHTML =
    students.map(s => `<option value="${s.id}">${esc(s.name)}</option>`).join("");

  let fees = await api("/api/fees");
  if (document.getElementById("onlyUnpaid").checked) fees = fees.filter(f => f.status === "Unpaid");
  let html = "<tr><th>Student</th><th>Month</th><th>Amount</th><th>Status</th><th>Paid on</th><th>Action</th></tr>";
  fees.forEach(f => html += `<tr><td>${esc(f.name)}</td><td>${esc(f.month)}</td><td>${f.amount}</td>
    <td class="${f.status}">${f.status}</td><td>${esc(f.paid_date)}</td><td>
    ${f.status === "Unpaid" ? `<button onclick="markPaid(${f.id})">Mark paid</button>` : ""}
    <button onclick="removeFee(${f.id})">Delete</button></td></tr>`);
  document.getElementById("table").innerHTML = html;
}

async function addFee() {
  const result = await api("/api/fees", "POST", {
    student_id: document.getElementById("student").value,
    month: document.getElementById("month").value,
    amount: document.getElementById("amount").value,
    status: document.getElementById("status").value });
  if (result.error) return alert(result.error);
  document.getElementById("amount").value = "";
  load();
}

async function markPaid(id) { await api(`/api/fees/${id}/paid`, "PUT"); load(); }
async function removeFee(id) { if (confirm("Delete this record?")) { await api("/api/fees/" + id, "DELETE"); load(); } }

load();
