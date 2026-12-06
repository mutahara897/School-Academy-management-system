# Run:  python create_teacher.py <username> <password>
import sys
from werkzeug.security import generate_password_hash
from database import create_tables, execute

if len(sys.argv) != 3:
    print("Usage: python create_teacher.py <username> <password>")
    sys.exit()

create_tables()
execute("INSERT INTO teachers (username, password) VALUES (?,?)",
        (sys.argv[1], generate_password_hash(sys.argv[2])))
print("Teacher created:", sys.argv[1])
