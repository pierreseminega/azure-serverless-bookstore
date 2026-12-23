
from database import get_db_connection
from azure_search_index import upsert_book, get_search_clients


def populate_books_index():
    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT book_id, title, author, category, price, stock
            FROM books
            ORDER BY book_id
        """)

        rows = cursor.fetchall()

        if not rows:
            print("No books found in PostgreSQL.")
            return

        successful = 0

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

            print(
                f"Uploaded book {book['book_id']}: "
                f"{book['title']} - {result['action']}"
            )

            successful += 1

        print(f"\nSuccessfully uploaded: {successful} books")

    finally:
        cursor.close()
        conn.close()

    # Verify the documents in Azure AI Search.
    _, search_client, index_name = get_search_clients()

    documents = list(search_client.search(search_text="*"))

    print("\nAzure AI Search verification")
    print("Index:", index_name)
    print("Documents found:", len(documents))

    for document in documents:
        print(
            document["book_id"],
            document["title"],
            document["author"]
        )


if __name__ == "__main__":
    populate_books_index()
