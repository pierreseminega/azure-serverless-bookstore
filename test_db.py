
from database import get_db_connection

try:
    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT version();")
    version = cursor.fetchone()

    print("PostgreSQL connection successful!")
    print(version[0])

    cursor.execute("SELECT COUNT(*) FROM books;")
    book_count = cursor.fetchone()[0]

    print(f"Number of books in database: {book_count}")

    cursor.close()
    connection.close()

except Exception as error:
    print("Database connection failed:")
    print(error)
