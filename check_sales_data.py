from database import get_db_connection

conn = get_db_connection()
cursor = conn.cursor()

print("\n===== ORDERS =====")

cursor.execute("""
    SELECT order_id, status, total_amount, created_at
    FROM orders
    ORDER BY created_at DESC
    LIMIT 10
""")

for row in cursor.fetchall():
    print(row)

print("\n===== PAYMENTS =====")

cursor.execute("""
    SELECT order_id, payment_status, amount
    FROM payments
    ORDER BY processed_at DESC
    LIMIT 10
""")

for row in cursor.fetchall():
    print(row)

print("\n===== INVENTORY RESERVATIONS =====")

cursor.execute("""
    SELECT order_id, reservation_status
    FROM inventory_reservations
    ORDER BY reserved_at DESC
    LIMIT 10
""")

for row in cursor.fetchall():
    print(row)

cursor.close()
conn.close()