import json
import logging
import uuid

from database import get_db_connection


def process_payment(order):
    """
    Simulate payment authorization for a bookstore order.
    Prevent duplicate payment records using order_id.
    """

    order_id = order.get("orderId")
    amount = order.get("totalAmount")

    if not order_id or amount is None:
        raise ValueError("Order ID and total amount are required")

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        # Check whether this order was already processed.
        cursor.execute(
            """
            SELECT payment_status
            FROM payments
            WHERE order_id = %s
            """,
            (order_id,)
        )

        existing_payment = cursor.fetchone()

        if existing_payment:
            logging.info(
                "Payment already processed for order %s",
                order_id
            )
            return {
                "orderId": order_id,
                "paymentStatus": existing_payment[0],
                "duplicate": True
            }

        # Simulate payment authorization.
        payment_id = str(uuid.uuid4())
        transaction_reference = f"SIM-{uuid.uuid4().hex[:12]}"

        cursor.execute(
            """
            INSERT INTO payments (
                payment_id,
                order_id,
                amount,
                payment_status,
                transaction_reference
            )
            VALUES (%s, %s, %s, %s, %s)
            """,
            (
                payment_id,
                order_id,
                amount,
                "Authorized",
                transaction_reference
            )
        )

        cursor.execute(
            """
            UPDATE orders
            SET status = %s
            WHERE order_id = %s
            """,
            ("PaymentAuthorized", order_id)
        )

        connection.commit()

        logging.info(
            "Payment authorized for order %s",
            order_id
        )

        return {
            "orderId": order_id,
            "paymentId": payment_id,
            "paymentStatus": "Authorized",
            "transactionReference": transaction_reference,
            "duplicate": False
        }

    except Exception:
        connection.rollback()
        logging.exception("Payment processing failed")
        raise

    finally:
        cursor.close()
        connection.close()


def process_payment_message(message_body):
    """Convert a Service Bus message into an order and process it."""

    order = json.loads(message_body)
    return process_payment(order)