from datetime import datetime, timezone
import azure.functions as func
from function_app import search_index_refresh

# Construct an Event Grid event.
event = func.EventGridEvent(
    id="local-test-event-001",
    data={"bookId": 2},
    topic="/local/bookstore",
    subject="books/2",
    event_type="BookUpdated",
    event_time=datetime.now(timezone.utc),
    data_version="1.0"
)

# Invoke the actual F8 function handler.
search_index_refresh(event)

print("PASS: F8 Event Grid trigger handler executed.")