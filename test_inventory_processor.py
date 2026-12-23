
from inventory_processor import reserve_inventory
from database import get_db_connection


def get_latest_order():
    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT order_id
        FROM orders
        ORDER BY created_at DESC
        LIMIT 1
        """
    )

    result = cursor.fetchone()

    cursor.close()
    connection.close()

    return str(result[0]) if result else None


def get_order_items(order_id):
    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT book_id, quantity
        FROM order_items
        WHERE order_id = %s
        """,
        (order_id,)
    )

    items = cursor.fetchall()

    cursor.close()
    connection.close()

    return items


def get_book_stock(book_id):
    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT stock FROM books WHERE book_id = %s",
        (book_id,)
    )

    stock = cursor.fetchone()[0]

    cursor.close()
    connection.close()

    return stock


def test_inventory_reservation():
    order_id = get_latest_order()

    if not order_id:
        raise Exception("No order found. Submit a checkout first.")

    items = get_order_items(order_id)

    if not items:
        raise Exception("The selected order has no items.")

    # Capture stock before reservation.
    stock_before = {
        book_id: get_book_stock(book_id)
        for book_id, quantity in items
    }

    result = reserve_inventory({
        "orderId": order_id
    })

    print("\nInventory reservation result:")
    print(result)

    if result["reservationStatus"] == "Reserved":
        for book_id, quantity in items:
            expected_stock = stock_before[book_id] - quantity
            actual_stock = get_book_stock(book_id)

            assert actual_stock == expected_stock

        print("Stock deduction: PASSED")

    elif result["reservationStatus"] == "Rejected":
        for book_id, quantity in items:
            actual_stock = get_book_stock(book_id)

            assert actual_stock == stock_before[book_id]

        print("Insufficient stock protection: PASSED")

    # Run again to verify duplicate protection.
    duplicate_result = reserve_inventory({
        "orderId": order_id
    })

    assert duplicate_result["duplicate"] is True

    print("Duplicate reservation protection: PASSED")


if __name__ == "__main__":
    test_inventory_reservation()
