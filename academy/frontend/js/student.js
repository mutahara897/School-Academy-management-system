async function load() {
  const p = await api("/api/my/profile");
  document.getElementById("welcome").innerText = "Welcome, " + p.name;
  const rows = [["Name", p.name], ["Class", p.class_name], ["Address", p.address], ["Phone", p.phone],
    ["Parent phone", p.parent_phone], ["Attendance note", p.attendance], ["Fees note", p.fees],
    ["Results", p.results]].concat(p.extra.map(e => [e.name, e.value]));
  document.getElementById("profile").innerHTML =
    rows.map(r => `<tr><th>${esc(r[0])}</th><td>${esc(r[1])}</td></tr>`).join("");

  const a = await api("/api/my/announcements");
  document.getElementById("announcements").innerHTML = a.length
    ? a.map(x => `<p><b>${esc(x.title)}</b> <small>(${esc(x.date)})</small><br>${esc(x.message)}</p>`).join("")
    : "No announcements.";

  const att = await api("/api/my/attendance");
  document.getElementById("attSummary").innerText = att.total
    ? `Present ${att.present} of ${att.total} days (${Math.round(att.present * 100 / att.total)}%)`
    : "No attendance marked yet.";
  document.getElementById("attendance").innerHTML = "<tr><th>Date</th><th>Status</th></tr>" +
    att.records.map(r => `<tr><td>${esc(r.date)}</td><td class="${esc(r.status)}">${esc(r.status)}</td></tr>`).join("");

  const fees = await api("/api/my/fees");
  document.getElementById("fees").innerHTML = "<tr><th>Month</th><th>Amount</th><th>Status</th><th>Paid on</th></tr>" +
    fees.map(f => `<tr><td>${esc(f.month)}</td><td>${f.amount}</td><td class="${f.status}">${f.status}</td>
      <td>${esc(f.paid_date)}</td></tr>`).join("");

  const sch = await api("/api/my/schedule");
  document.getElementById("schedule").innerHTML = "<tr><th>Day</th><th>Start</th><th>End</th><th>Subject</th></tr>" +
    sch.map(i => `<tr><td>${esc(i.day)}</td><td>${esc(i.start_time)}</td><td>${esc(i.end_time)}</td>
      <td>${esc(i.subject)}</td></tr>`).join("");

  const groups = await api("/api/my/files");
  document.getElementById("files").innerHTML = groups.length ? groups.map(g => `<h4>${esc(g.name)}</h4><ul>` +
    g.files.map(f => `<li>[${esc(f.category)}] <a href="/api/my/files/${f.id}">${esc(f.original_name)}</a></li>`).join("") +
    "</ul>").join("") : "No files yet.";
}
load();
