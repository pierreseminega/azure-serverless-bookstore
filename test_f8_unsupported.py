from event_processor import process_book_event

event = {
    "eventType": "OrderCreated",
    "data": {"orderId": "TEST-001"}
}

result = process_book_event(event)

print(result)

assert result["status"] == "ignored"

print("PASS: Unsupported events are ignored.")