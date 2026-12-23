
import logging
import uuid

from database import get_db_connection


def process_notification(order):
    """
    Prepare a simulated order confirmation notification.
    Prevent duplicate notifications for the same order.
    """

    order_id = order.get("orderId")

    if not order_id:
        raise ValueError("Order ID is required")

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        # Lock the order while processing this notification.
        cursor.execute(
            """
            SELECT
                o.order_id,
                o.total_amount,
                c.full_name,
                c.email
            FROM orders o
            JOIN customers c
                ON o.customer_id = c.customer_id
            WHERE o.order_id = %s
            FOR UPDATE OF o
            """,
            (order_id,)
        )

        order_details = cursor.fetchone()

        if not order_details:
            raise ValueError(
                f"Order or customer not found for {order_id}"
            )

        db_order_id, total, customer_name, email = order_details

        # Check for an existing notification.
        cursor.execute(
            """
            SELECT notification_status
            FROM notification_logs
            WHERE order_id = %s
            """,
            (order_id,)
        )

        existing = cursor.fetchone()

        if existing:
            logging.info(
                "Notification already processed for order %s",
                order_id
            )

            return {
                "orderId": order_id,
                "notificationStatus": existing[0],
                "duplicate": True
            }

        # Retrieve the order items.
        cursor.execute(
            """
            SELECT b.title, oi.quantity, oi.unit_price,
                   oi.subtotal
            FROM order_items oi
            JOIN books b ON oi.book_id = b.book_id
            WHERE oi.order_id = %s
            ORDER BY oi.order_item_id
            """,
            (order_id,)
        )

        items = cursor.fetchall()

        if not items:
            raise ValueError("No order items found")

        # Build the confirmation message.
        item_lines = []

        for title, quantity, unit_price, subtotal in items:
            item_lines.append(
                f"{title} - Quantity: {quantity} - "
                f"Subtotal: ${subtotal:.2f}"
            )

        subject = f"Bookstore Order Confirmation - {order_id}"

        message_body = (
            f"Hello {customer_name},\n\n"
            f"Thank you for your bookstore order.\n\n"
            f"Order ID: {order_id}\n\n"
            f"Items:\n" +
            "\n".join(item_lines) +
            f"\n\nOrder Total: ${total:.2f}\n\n"
            "This is a simulated order confirmation."
        )

        notification_id = str(uuid.uuid4())

        # Record the simulated notification.
        cursor.execute(
            """
            INSERT INTO notification_logs (
                notification_id,
                order_id,
                recipient_email,
                subject,
                message_body,
                notification_status
            )
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (
                notification_id,
                order_id,
                email,
                subject,
                message_body,
                "Simulated"
            )
        )

        connection.commit()

        logging.info(
            "Simulated notification prepared for %s",
            email
        )

        print("\n========== ORDER CONFIRMATION ==========")
        print(f"To: {email}")
        print(f"Subject: {subject}")
        print(message_body)
        print("========================================")

        return {
            "orderId": order_id,
            "notificationId": notification_id,
            "recipient": email,
            "notificationStatus": "Simulated",
            "duplicate": False
        }

    except Exception:
        connection.rollback()
        logging.exception("Notification processing failed")
        raise

    finally:
        cursor.close()
        connection.close()
