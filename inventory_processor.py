
import logging
import uuid

from database import get_db_connection


def reserve_inventory(order):
    """
    Reserve all books in an order.
    Stock is deducted only when every item is available.
    """

    order_id = order.get("orderId")

    if not order_id:
        raise ValueError("Order ID is required")

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        # Lock the order to prevent simultaneous reservations
        # for the same order.
        cursor.execute(
            """
            SELECT order_id
            FROM orders
            WHERE order_id = %s
            FOR UPDATE
            """,
            (order_id,)
        )

        if not cursor.fetchone():
            raise ValueError(f"Order {order_id} was not found")

        # Check whether this order was already processed.
        cursor.execute(
            """
            SELECT reservation_status
            FROM inventory_reservations
            WHERE order_id = %s
            """,
            (order_id,)
        )

        existing = cursor.fetchone()

        if existing:
            logging.info(
                "Inventory already processed for order %s",
                order_id
            )
            return {
                "orderId": order_id,
                "reservationStatus": existing[0],
                "duplicate": True
            }

        # Retrieve and lock all books belonging to this order.
        cursor.execute(
            """
            SELECT
                oi.book_id,
                oi.quantity,
                b.title,
                b.stock
            FROM order_items oi
            JOIN books b ON b.book_id = oi.book_id
            WHERE oi.order_id = %s
            ORDER BY oi.book_id
            FOR UPDATE OF b
            """,
            (order_id,)
        )

        items = cursor.fetchall()

        if not items:
            raise ValueError("Order contains no items")

        # Check every item before deducting any stock.
        unavailable = []

        for book_id, quantity, title, stock in items:
            if stock < quantity:
                unavailable.append(
                    f"{title}: requested {quantity}, available {stock}"
                )

        reservation_id = str(uuid.uuid4())

        if unavailable:
            details = "; ".join(unavailable)

            cursor.execute(
                """
                INSERT INTO inventory_reservations (
                    reservation_id,
                    order_id,
                    reservation_status,
                    reservation_details
                )
                VALUES (%s, %s, %s, %s)
                """,
                (
                    reservation_id,
                    order_id,
                    "Rejected",
                    details
                )
            )

            cursor.execute(
                """
                UPDATE orders
                SET status = %s
                WHERE order_id = %s
                """,
                ("InventoryRejected", order_id)
            )

            connection.commit()

            logging.warning(
                "Inventory rejected for order %s: %s",
                order_id,
                details
            )

            return {
                "orderId": order_id,
                "reservationStatus": "Rejected",
                "details": details,
                "duplicate": False
            }

        # All books are available. Deduct stock.
        for book_id, quantity, title, stock in items:
            cursor.execute(
                """
                UPDATE books
                SET stock = stock - %s
                WHERE book_id = %s
                """,
                (quantity, book_id)
            )

        cursor.execute(
            """
            INSERT INTO inventory_reservations (
                reservation_id,
                order_id,
                reservation_status,
                reservation_details
            )
            VALUES (%s, %s, %s, %s)
            """,
            (
                reservation_id,
                order_id,
                "Reserved",
                "All requested books successfully reserved"
            )
        )

        cursor.execute(
            """
            UPDATE orders
            SET status = %s
            WHERE order_id = %s
            """,
            ("InventoryReserved", order_id)
        )

        connection.commit()

        logging.info(
            "Inventory successfully reserved for order %s",
            order_id
        )

        return {
            "orderId": order_id,
            "reservationId": reservation_id,
            "reservationStatus": "Reserved",
            "duplicate": False
        }

    except Exception:
        connection.rollback()
        logging.exception("Inventory reservation failed")
        raise

    finally:
        cursor.close()
        connection.close()
