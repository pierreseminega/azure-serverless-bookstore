
from database import get_db_connection
from azure_search_index import upsert_book


def refresh_book_index(book_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            SELECT book_id, title, author, category, price, stock
            FROM books
            WHERE book_id = %s
            """,
            (book_id,)
        )

        row = cursor.fetchone()

        if row is None:
            return {
                "status": "not_found",
                "book_id": book_id
            }

        book = {
            "book_id": row[0],
            "title": row[1],
            "author": row[2],
            "category": row[3],
            "price": float(row[4]),
            "stock": row[5]
        }

        result = upsert_book(book)

        return {
            "status": "success",
            **result
        }

    finally:
        cursor.close()
        conn.close()


def process_book_event(event):
    event_type = event.get("eventType")
    data = event.get("data", {})

    if event_type not in ("BookCreated", "BookUpdated"):
        return {
            "status": "ignored",
            "event_type": event_type
        }

    book_id = data.get("bookId")

    if book_id is None:
        raise ValueError("Event is missing bookId.")

    return refresh_book_index(int(book_id))
