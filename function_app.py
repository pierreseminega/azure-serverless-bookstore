import azure.functions as func
import json
import logging
import uuid
from database import get_db_connection
from datetime import datetime, timezone
from servicebus_client import send_order_event
from payment_processor import process_payment
from inventory_processor import reserve_inventory
from notification_processor import process_notification
from image_processor import process_book_cover
from scheduled_tasks import run_scheduled_tasks
from event_processor import process_book_event

app = func.FunctionApp(
    http_auth_level=func.AuthLevel.ANONYMOUS
)


# F1 - Search and retrieve all books
@app.route(route="books", methods=["GET"])
def get_books(req: func.HttpRequest) -> func.HttpResponse:
    connection = None
    cursor = None

    try:
        search_query = req.params.get("q", "").strip()

        connection = get_db_connection()
        cursor = connection.cursor()

        if search_query:
            sql = """
                SELECT
                    book_id AS id,
                    title,
                    author,
                    category,
                    price::float AS price,
                    stock
                FROM books
                WHERE title ILIKE %s
                   OR author ILIKE %s
                   OR category ILIKE %s
                ORDER BY book_id;
            """
            search_term = f"%{search_query}%"
            cursor.execute(
                sql,
                (search_term, search_term, search_term)
            )
        else:
            sql = """
                SELECT
                    book_id AS id,
                    title,
                    author,
                    category,
                    price::float AS price,
                    stock
                FROM books
                ORDER BY book_id;
            """
            cursor.execute(sql)

        results = cursor.fetchall()

        column_names = [column[0] for column in cursor.description]
        books_result = [
            dict(zip(column_names, row))
            for row in results
        ]

        response = {
            "success": True,
            "count": len(books_result),
            "books": books_result
        }

        return func.HttpResponse(
            json.dumps(response),
            status_code=200,
            mimetype="application/json"
        )

    except Exception as error:
        print(f"Database error retrieving books: {error}")
        return func.HttpResponse(
            json.dumps({
                "success": False,
                "message": "Unable to retrieve books"
            }),
            status_code=500,
            mimetype="application/json"
        )

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


@app.route(route="books/{book_id}", methods=["GET"])
def get_book_by_id(req: func.HttpRequest) -> func.HttpResponse:
    connection = None
    cursor = None

    try:
        book_id = req.route_params.get("book_id")

        if not book_id or not book_id.isdigit():
            return func.HttpResponse(
                json.dumps({
                    "success": False,
                    "message": "Invalid book ID"
                }),
                status_code=400,
                mimetype="application/json"
            )

        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT
                book_id AS id,
                title,
                author,
                category,
                price::float AS price,
                stock
            FROM books
            WHERE book_id = %s;
            """,
            (int(book_id),)
        )

        result = cursor.fetchone()

        if result is None:
            return func.HttpResponse(
                json.dumps({
                    "success": False,
                    "message": "Book not found"
                }),
                status_code=404,
                mimetype="application/json"
            )

        column_names = [column[0] for column in cursor.description]
        book = dict(zip(column_names, result))

        return func.HttpResponse(
            json.dumps({
                "success": True,
                "book": book
            }),
            status_code=200,
            mimetype="application/json"
        )

    except Exception as error:
        print(f"Database error retrieving book: {error}")
        return func.HttpResponse(
            json.dumps({
                "success": False,
                "message": "Unable to retrieve book"
            }),
            status_code=500,
            mimetype="application/json"
        )

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()



# F2 - Submit checkout order
@app.route(route="orders", methods=["POST"])
def submit_order(req: func.HttpRequest) -> func.HttpResponse:
    connection = None
    cursor = None

    try:
        data = req.get_json()

        if not isinstance(data, dict):
            return func.HttpResponse(
                json.dumps({
                    "success": False,
                    "message": "Request body must be a JSON object"
                }),
                status_code=400,
                mimetype="application/json"
            )

        customer_id = data.get("customerId")
        items = data.get("items")

        if not isinstance(customer_id, str) or not customer_id.strip():
            return func.HttpResponse(
                json.dumps({
                    "success": False,
                    "message": "Customer ID is required"
                }),
                status_code=400,
                mimetype="application/json"
            )

        if not isinstance(items, list) or not items:
            return func.HttpResponse(
                json.dumps({
                    "success": False,
                    "message": "Shopping cart cannot be empty"
                }),
                status_code=400,
                mimetype="application/json"
            )

        # Validate item structure and combine duplicate book IDs.
        quantities = {}

        for item in items:
            if not isinstance(item, dict):
                return func.HttpResponse(
                    json.dumps({
                        "success": False,
                        "message": "Each cart item must be an object"
                    }),
                    status_code=400,
                    mimetype="application/json"
                )

            book_id = item.get("bookId")
            quantity = item.get("quantity")

            if isinstance(book_id, bool) or not isinstance(book_id, int) or book_id <= 0:
                return func.HttpResponse(
                    json.dumps({
                        "success": False,
                        "message": "Book ID must be a positive integer"
                    }),
                    status_code=400,
                    mimetype="application/json"
                )

            if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity <= 0:
                return func.HttpResponse(
                    json.dumps({
                        "success": False,
                        "message": "Quantity must be a positive integer"
                    }),
                    status_code=400,
                    mimetype="application/json"
                )

            quantities[book_id] = quantities.get(book_id, 0) + quantity

        connection = get_db_connection()
        cursor = connection.cursor()

        # Confirm that the customer exists.
        cursor.execute(
            "SELECT customer_id FROM customers WHERE customer_id = %s;",
            (customer_id.strip(),)
        )

        if cursor.fetchone() is None:
            connection.rollback()
            return func.HttpResponse(
                json.dumps({
                    "success": False,
                    "message": "Customer not found"
                }),
                status_code=404,
                mimetype="application/json"
            )

        validated_items = []
        total_amount = 0

        # Retrieve books and lock their rows during this transaction.
        for book_id, quantity in quantities.items():
            cursor.execute(
                """
                SELECT book_id, title, price, stock
                FROM books
                WHERE book_id = %s
                FOR UPDATE;
                """,
                (book_id,)
            )

            book = cursor.fetchone()

            if book is None:
                connection.rollback()
                return func.HttpResponse(
                    json.dumps({
                        "success": False,
                        "message": f"Book ID {book_id} not found"
                    }),
                    status_code=404,
                    mimetype="application/json"
                )

            db_book_id, title, price, stock = book

            if quantity > stock:
                connection.rollback()
                return func.HttpResponse(
                    json.dumps({
                        "success": False,
                        "message": f"Insufficient stock for {title}"
                    }),
                    status_code=409,
                    mimetype="application/json"
                )

            subtotal = price * quantity
            total_amount += subtotal

            validated_items.append({
                "bookId": db_book_id,
                "title": title,
                "quantity": quantity,
                "unitPrice": float(price),
                "subtotal": float(subtotal)
            })

        order_id = str(uuid.uuid4())

        # Insert the order header.
        cursor.execute(
            """
            INSERT INTO orders
                (order_id, customer_id, total_amount, status)
            VALUES (%s, %s, %s, %s);
            """,
            (order_id, customer_id.strip(), total_amount, "Pending")
        )

        # Insert the individual order items.
        for item in validated_items:
            cursor.execute(
                """
                INSERT INTO order_items
                    (order_id, book_id, quantity, unit_price, subtotal)
                VALUES (%s, %s, %s, %s, %s);
                """,
                (
                    order_id,
                    item["bookId"],
                    item["quantity"],
                    item["unitPrice"],
                    item["subtotal"]
                )
            )

        # Save the order and order items in PostgreSQL.
        connection.commit()
 
        # Construct the event payload
        order = {
            "orderId": order_id,
            "customerId": customer_id.strip(),
            "items": validated_items,
            "totalAmount": round(float(total_amount), 2),
            "status": "Pending",
            "createdAt": datetime.now(timezone.utc).isoformat()
        }

        # Publish the order event after the database transaction commits
        send_order_event(order)

        return func.HttpResponse(
            json.dumps({
                "success": True,
                "message": "Order submitted and event published successfully",
                "order": order
            }),
            status_code=202,
            mimetype="application/json"
        )

    except ValueError:
        if connection:
            connection.rollback()

        return func.HttpResponse(
            json.dumps({
                "success": False,
                "message": "Invalid JSON request"
            }),
            status_code=400,
            mimetype="application/json"
        )

    except Exception as error:
        if connection:
            connection.rollback()

        print(f"Database error submitting order: {error}")

        return func.HttpResponse(
            json.dumps({
                "success": False,
                "message": "Unable to submit order"
            }),
            status_code=500,
            mimetype="application/json"
        )

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()



# F3 - Payment Processing
@app.function_name(name="F3PaymentProcessing")
@app.service_bus_topic_trigger(
    arg_name="message",
    topic_name="order-events",
    subscription_name="payment",
    connection="SERVICE_BUS_CONNECTION_STRING"
)
def payment_processing_trigger(message: func.ServiceBusMessage):
    logging.info("F3: Payment Processing triggered")

    message_body = message.get_body().decode("utf-8")
    order = json.loads(message_body)

    result = process_payment(order)

    logging.info("F3 payment result: %s", result)


# F4 - Inventory Reservation
@app.function_name(name="F4InventoryReservation")
@app.service_bus_topic_trigger(
    arg_name="message",
    topic_name="order-events",
    subscription_name="inventory",
    connection="SERVICE_BUS_CONNECTION_STRING"
)
def inventory_reservation_trigger(message: func.ServiceBusMessage):
    logging.info("F4: Inventory Reservation triggered")

    message_body = message.get_body().decode("utf-8")
    order = json.loads(message_body)

    result = reserve_inventory(order)

    logging.info("F4 inventory result: %s", result)


# F5 - Customer Notifications
@app.function_name(name="F5CustomerNotifications")
@app.service_bus_topic_trigger(
    arg_name="message",
    topic_name="order-events",
    subscription_name="notifications",
    connection="SERVICE_BUS_CONNECTION_STRING"
)
def customer_notifications_trigger(message: func.ServiceBusMessage):
    logging.info("F5: Customer Notifications triggered")

    message_body = message.get_body().decode("utf-8")
    order = json.loads(message_body)

    result = process_notification(order)

    logging.info("F5 notification result: %s", result)

# F6 - BookCoverImageProcessing
@app.function_name(name="F6BookCoverImageProcessing")
@app.blob_trigger(
    arg_name="myblob",
    path="book-covers/{name}",
    connection="STORAGE_CONNECTION_STRING",
    source="EventGrid"
)
def book_cover_image_processing(myblob: func.InputStream):
    logging.info(
        "F6: Book cover image processing triggered for %s",
        myblob.name
    )

    try:
        blob_bytes = myblob.read()

        result = process_book_cover(
            myblob.name.split("/")[-1],
            blob_bytes
        )

        logging.info("F6 processing completed: %s", result)

    except Exception:
        logging.exception(
            "F6 failed to process book cover: %s",
            myblob.name
        )
        raise


# F7 - Daily Scheduled Tasks
@app.function_name(name="F7DailyScheduledTasks")
@app.timer_trigger(
    schedule="0 0 13 * * *",
    arg_name="mytimer",
    run_on_startup=False,
    use_monitor=True
)
def daily_scheduled_tasks(mytimer: func.TimerRequest):
    logging.info("F7: Daily scheduled tasks started.")

    if mytimer.past_due:
        logging.warning("F7 timer execution is past due.")

    try:
        run_scheduled_tasks()
        logging.info("F7: Daily scheduled tasks completed successfully.")

    except Exception:
        logging.exception("F7: Scheduled tasks failed.")
        raise

# F8 - Search function / Event Grid trigger
@app.function_name(name="F8SearchIndexRefresh")
@app.event_grid_trigger(arg_name="event")
def search_index_refresh(event: func.EventGridEvent):
    logging.info("F8: Event Grid search index refresh triggered.")

    try:
        event_data = {
            "eventType": event.event_type,
            "data": event.get_json()
        }

        result = process_book_event(event_data)

        logging.info("F8 search index result: %s", result)

    except Exception:
        logging.exception("F8: Search index refresh failed.")
        raise