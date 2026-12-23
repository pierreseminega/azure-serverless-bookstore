import json
from event_processor import process_book_event

event = {
    "eventType": "BookUpdated",
    "data": {"bookId": 2}
}

first_result = process_book_event(event)
second_result = process_book_event(event)

with open("local_search_index.json", "r", encoding="utf-8") as file:
    documents = json.load(file)

book_records = [
    item for item in documents
    if item["book_id"] == 2
]

assert first_result["status"] == "success"
assert second_result["status"] == "success"
assert len(book_records) == 1

print("PASS: Duplicate events do not create duplicate book records.")