// Draws the top menu. Teachers and students get different menus.
const role = localStorage.getItem("role");
const links = role === "student"
  ? [["student.html", "My Page"], ["account.html", "Change Password"]]
  : [["dashboard.html", "Dashboard"], ["students.html", "Students"], ["attendance.html", "Attendance"],
     ["fees.html", "Fees"], ["classes.html", "Classes"], ["schedule.html", "Schedule"],
     ["groups.html", "Groups & Files"], ["announcements.html", "Announcements"],
     ["teachers.html", "Teachers"], ["account.html", "Change Password"]];
document.write("<nav>" + links.map(l => `<a href="${l[0]}">${l[1]}</a>`).join("") +
  '<button onclick="logout()">Logout</button></nav>');
