async function change() {
  const newPassword = document.getElementById("new").value;
  if (newPassword !== document.getElementById("again").value) return alert("New passwords do not match");
  const result = await api("/api/change-password", "POST", {
    old_password: document.getElementById("old").value, new_password: newPassword });
  alert(result.error || "Password changed");
  if (!result.error) ["old", "new", "again"].forEach(id => document.getElementById(id).value = "");
}
