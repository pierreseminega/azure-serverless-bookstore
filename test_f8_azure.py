from event_processor import process_book_event
from azure_search_index import get_search_clients


# Test a BookUpdated event for book ID 2.
event = {
    "eventType": "BookUpdated",
    "data": {
        "bookId": 2
    }
}

result = process_book_event(event)

print("F8 processing result:", result)

assert result["status"] == "success"
assert result["book_id"] == 2

# Verify the document exists in Azure AI Search.
_, search_client, _ = get_search_clients()

document = search_client.get_document(key="2")

print("\nVerified Azure AI Search document:")
print("Book ID:", document["book_id"])
print("Title:", document["title"])
print("Author:", document["author"])
print("Stock:", document["stock"])

assert document["book_id"] == "2"

# Test duplicate event: should update, not create another document.
duplicate_result = process_book_event(event)

assert duplicate_result["status"] == "success"

documents = list(search_client.search(search_text="*"))

assert len(documents) == 5

print("\nPASS: F8 updates Azure AI Search.")
print("PASS: Duplicate event does not create another document.")
print("PASS: Total documents:", len(documents))
