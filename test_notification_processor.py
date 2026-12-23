
from notification_processor import process_notification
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


def test_notification_processing():
    order_id = get_latest_order()

    if not order_id:
        raise Exception(
            "No order found. Submit a checkout first."
        )

    event = {
        "orderId": order_id
    }

    result = process_notification(event)

    print("\nNotification result:")
    print(result)

    assert result["notificationStatus"] == "Simulated"

    # Verify the notification record in PostgreSQL.
    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT recipient_email, subject, message_body,
               notification_status
        FROM notification_logs
        WHERE order_id = %s
        """,
        (order_id,)
    )

    record = cursor.fetchone()

    assert record is not None
    assert record[0] == "john.customer@example.com"
    assert record[3] == "Simulated"

    print("Notification record: PASSED")

    cursor.close()
    connection.close()

    # Test duplicate protection.
    duplicate_result = process_notification(event)

    assert duplicate_result["duplicate"] is True

    print("Duplicate notification protection: PASSED")


if __name__ == "__main__":
    test_notification_processing()
