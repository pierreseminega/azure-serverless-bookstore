
from database import get_db_connection
from search_index import upsert_book


def populate_index():
    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT book_id, title, author, category, price, stock
            FROM books
            ORDER BY book_id
        """)

        rows = cursor.fetchall()

        for row in rows:
            book = {
                "book_id": row[0],
                "title": row[1],
                "author": row[2],
                "category": row[3],
                "price": float(row[4]),
                "stock": row[5]
            }

            result = upsert_book(book)
            print("Indexed:", result)

        print(f"Successfully processed {len(rows)} books.")

    finally:
        cursor.close()
        conn.close()


if __name__ == "__main__":
    populate_index()
