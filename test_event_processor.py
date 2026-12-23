from event_processor import process_book_event
import json
import os

event = {
    "eventType": "BookUpdated",
    "data": {
        "bookId": 2
    }
}

result = process_book_event(event)

print("\nF8 TEST RESULT:")
print(result)

assert result["status"] == "success"
assert result["book_id"] == 2

assert os.path.exists("local_search_index.json")

with open("local_search_index.json", "r", encoding="utf-8") as file:
    documents = json.load(file)

book = next(
    item for item in documents
    if item["book_id"] == 2
)

assert book["title"] == "Cloud Computing with Azure"

print("\nF8 EVENT PROCESSOR TEST PASSED.")