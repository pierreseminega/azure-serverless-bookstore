
from payment_processor import process_payment
from database import get_db_connection


def get_latest_order():
    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT order_id, customer_id, total_amount, status
        FROM orders
        ORDER BY created_at DESC
        LIMIT 1
        """
    )

    result = cursor.fetchone()
    cursor.close()
    connection.close()

    return result


def test_payment_processing():
    order = get_latest_order()

    if not order:
        raise Exception("No order found. Submit a checkout first.")

    order_id, customer_id, amount, status = order

    event = {
        "orderId": str(order_id),
        "customerId": customer_id,
        "totalAmount": float(amount)
    }

    result = process_payment(event)

    print("\nPayment result:")
    print(result)

    assert result["paymentStatus"] == "Authorized"

    # Run again to verify duplicate protection.
    duplicate_result = process_payment(event)

    assert duplicate_result["duplicate"] is True

    print("\nDuplicate protection: PASSED")


if __name__ == "__main__":
    test_payment_processing()
