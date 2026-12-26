from backend.database import get_connection

conn = get_connection()

try:
    conn.execute(
        "UPDATE users SET role = ? WHERE id = ?",
        ("admin", 1)
    )
    conn.commit()
    print("Admin role updated successfully")

finally:
    conn.close()