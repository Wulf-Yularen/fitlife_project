# create_admin.py
from werkzeug.security import generate_password_hash
from db import get_connection

username = "admin"
password = "123456"  # замени на желаемый пароль

hash_ = generate_password_hash(password)

conn = get_connection()
cursor = conn.cursor()
cursor.execute("INSERT INTO users (username, password_hash, role) VALUES (%s, %s, %s)",
               (username, hash_, "admin"))
conn.commit()
cursor.close()
conn.close()
print("Admin created")
