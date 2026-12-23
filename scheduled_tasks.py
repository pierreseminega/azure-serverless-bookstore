
from database import get_db_connection
from datetime import date


LOW_STOCK_THRESHOLD = 5


def check_low_stock():
    """Find books with stock at or below the threshold."""

    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            SELECT book_id, title, stock
            FROM books
            WHERE stock <= %s
            ORDER BY stock ASC
            """,
            (LOW_STOCK_THRESHOLD,)
        )

        low_stock_books = cursor.fetchall()

        print("\n===== LOW STOCK REPORT =====")

        if not low_stock_books:
            print("No books are currently low in stock.")
        else:
            for book in low_stock_books:
                print(
                    f"Book ID: {book[0]} | "
                    f"Title: {book[1]} | "
                    f"Remaining stock: {book[2]}"
                )

        print(f"Low-stock books found: {len(low_stock_books)}")

        return low_stock_books

    finally:
        cursor.close()
        conn.close()


def generate_daily_sales_summary(report_date=None):
    """
    Generate a sales summary for specific date.
    Default to the current database state.
    """

    conn = get_db_connection()
    cursor = conn.cursor()

    try:

        if report_date is None:
            cursor.execute("SELECT CURRENT_DATE")
            report_date = cursor.fetchone()[0]

        cursor.execute(
            """
            SELECT
                COUNT(*) AS total_orders,
                COALESCE(SUM(o.total_amount), 0) AS total_revenue
            FROM orders o
            WHERE o.created_at >= %s
              AND o.created_at < %s + INTERVAL '1 day'
              AND EXISTS (
                  SELECT 1
                  FROM payments p
                  WHERE p.order_id = o.order_id
                    AND p.payment_status = 'Authorized'
              )
              AND EXISTS (
                  SELECT 1
                  FROM inventory_reservations ir
                  WHERE ir.order_id = o.order_id
                    AND ir.reservation_status = 'Reserved'
              )
            """,
            (report_date, report_date)
        )

        result = cursor.fetchone()

        summary = {
            "report_date": str(report_date),
            "total_orders": result[0],
            "total_revenue": result[1]
        }

        print("\n===== DAILY SALES SUMMARY =====")
        print(f"Report date: {summary['report_date']}")
        print(f"Successful orders: {summary['total_orders']}")
        print(f"Total sales revenue: ${summary['total_revenue']:.2f}")

        return summary

    finally:
        cursor.close()
        conn.close()


def run_scheduled_tasks():
    """Run both scheduled bookstore tasks."""

    print("\nStarting F7 scheduled tasks...")

    check_low_stock()
    generate_daily_sales_summary()

    print("\nF7 scheduled tasks completed.")
