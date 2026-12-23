
from scheduled_tasks import (
    check_low_stock,
    generate_daily_sales_summary,
    run_scheduled_tasks
)

print("\nTEST 1: Low-stock monitoring")

low_stock_books = check_low_stock()

print("\nTEST 2: Daily sales summary")

sales_summary = generate_daily_sales_summary()

print("\nTEST 3: Run all scheduled tasks")

run_scheduled_tasks()

print("\n===== F7 TEST RESULTS =====")
print(f"Low-stock books found: {len(low_stock_books)}")
print(f"Successful orders: {sales_summary['total_orders']}")
print(f"Revenue: ${sales_summary['total_revenue']:.2f}")

print("\nF7 BUSINESS LOGIC TEST COMPLETED.")
