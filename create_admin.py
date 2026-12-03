import mysql.connector
from werkzeug.security import generate_password_hash

# Update these details to match your MySQL setup.
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "Swami@123",
    "database": "sales_management"
}

username = input("Enter admin username: ").strip()
password = input("Enter admin password: ")
email = input("Enter admin email: ").strip()
role = input("Role (Super Admin/Admin): ").strip()

if role not in ("Super Admin", "Admin"):
    raise ValueError("Role must be Super Admin or Admin.")

branch_id = None
if role == "Admin":
    branch_id = int(input("Enter assigned branch_id: "))

hashed_password = generate_password_hash(password)

conn = mysql.connector.connect(**DB_CONFIG)
cur = conn.cursor()
cur.execute(
    """INSERT INTO users (username, password, branch_id, role, email)
       VALUES (%s, %s, %s, %s, %s)""",
    (username, hashed_password, branch_id, role, email)
)
conn.commit()
cur.close()
conn.close()
print("User created successfully.")
