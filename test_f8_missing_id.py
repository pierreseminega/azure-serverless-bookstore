from event_processor import process_book_event

event = {
    "eventType": "BookUpdated",
    "data": {}
}

try:
    process_book_event(event)
    raise AssertionError("Expected ValueError was not raised.")

except ValueError as error:
    print("PASS:", error)