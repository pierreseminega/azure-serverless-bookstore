
from database import get_db_connection

conn = get_db_connection()
cursor = conn.cursor()

tables = ["books", "orders", "order_items"]

for table in tables:
    print(f"\nTable: {table}")

    cursor.execute("""
        SELECT column_name, data_type
        FROM information_schema.columns
        WHERE table_name = %s
        ORDER BY ordinal_position
    """, (table,))

    for column in cursor.fetchall():
        print(f"  {column[0]} - {column[1]}")

cursor.close()
conn.close()

print("\nDatabase structure check completed.")
