from database import get_db_connection

conn = get_db_connection()
cursor = conn.cursor()

cursor.execute("""
    SELECT
        o.order_id,
        o.status,
        o.total_amount,
        o.created_at,
        p.payment_status,
        ir.reservation_status
    FROM orders o
    LEFT JOIN payments p
        ON o.order_id = p.order_id
    LEFT JOIN inventory_reservations ir
        ON o.order_id = ir.order_id
    ORDER BY o.created_at DESC
""")

print("\n===== ORDER PROCESSING STATUS =====")

for row in cursor.fetchall():
    print(
        f"Order: {row[0]}\n"
        f"Order status: {row[1]}\n"
        f"Amount: ${row[2]}\n"
        f"Created: {row[3]}\n"
        f"Payment: {row[4]}\n"
        f"Inventory: {row[5]}\n"
    )

cursor.close()
conn.close()