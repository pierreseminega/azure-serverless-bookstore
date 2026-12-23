from database import get_db_connection

conn = get_db_connection()
cursor = conn.cursor()

cursor.execute("""
    SELECT book_id, title, stock
    FROM books
    ORDER BY book_id
""")

print("Current book inventory:")

for row in cursor.fetchall():
    print(f"ID: {row[0]} | {row[1]} | Stock: {row[2]}")

cursor.close()
conn.close()