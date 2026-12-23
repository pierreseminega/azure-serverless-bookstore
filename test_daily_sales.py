from datetime import date
from scheduled_tasks import generate_daily_sales_summary

summary = generate_daily_sales_summary(
    report_date=date(2026, 12, 6)
)

assert summary["total_orders"] == 2
assert float(summary["total_revenue"]) == 279.94

print("\nDaily sales test passed.")
