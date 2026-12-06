// Helpers used by every page

// Makes text safe before putting it inside HTML
function esc(text) {
  return String(text ?? "").replace(/[&<>"']/g,
    c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

// Talks to the backend. Sends the user to the login page if not allowed.
async function api(url, method = "GET", body = null) {
  const options = { method: method, headers: {} };
  if (body) {
    options.headers["Content-Type"] = "application/json";
    options.body = JSON.stringify(body);
  }
  const response = await fetch(url, options);
  if (response.status === 401 && !location.pathname.endsWith("login.html")) {
    localStorage.removeItem("role");
    location.href = "login.html";
  }
  return response.json();
}

async function logout() {
  await api("/api/logout", "POST");
  localStorage.removeItem("role");
  location.href = "login.html";
}

// Fills a <select> with the list of classes
async function loadClassDropdown(selectId, allOption = "") {
  const classes = await api("/api/classes");
  document.getElementById(selectId).innerHTML = allOption +
    classes.map(c => `<option value="${c.id}">${esc(c.name)} ${esc(c.section)}</option>`).join("");
}
