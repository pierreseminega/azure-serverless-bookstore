
from database import get_db_connection

def test_azure_database():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT current_database(), version()")
    result = cursor.fetchone()

    print("Database:", result[0])
    print("PostgreSQL:", result[1])

    cursor.execute("SELECT COUNT(*) FROM books")
    print("Books:", cursor.fetchone()[0])

    cursor.close()
    conn.close()

if __name__ == "__main__":
    test_azure_database()
