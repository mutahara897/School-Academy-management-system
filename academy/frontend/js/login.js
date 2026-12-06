async function login() {
  const result = await api("/api/login", "POST", {
    role: document.getElementById("role").value,
    username: document.getElementById("username").value,
    password: document.getElementById("password").value
  });
  if (result.ok) {
    localStorage.setItem("role", result.role);
    location.href = result.role === "student" ? "student.html" : "dashboard.html";
  } else {
    document.getElementById("error").innerText = result.error;
  }
}
// pressing Enter also logs in
document.addEventListener("keydown", e => { if (e.key === "Enter") login(); });
