# Test Results and Validation

This page summarizes the validation performed for the Azure Serverless Bookstore project. It distinguishes local functional tests from cloud integration evidence.

## Local validation

| Component | Validation | Result |
|---|---|---|
| F1 – Book Search | List, filter, retrieve, missing-book response, and database/API consistency | Passed |
| F2 – Checkout | Valid checkout, empty cart, invalid book, insufficient stock, unknown customer, and persistence | Passed |
| F3 – Payment | Valid, duplicate, invalid, and missing-order message handling | Passed |
| F4 – Inventory | Reservation, insufficient stock, duplicate reservation, and database checks | Passed |
| F5 – Notifications | Notification record creation, duplicate handling, customer lookup, and persistence | Passed; delivery simulated |
| Service Bus | Topic publishing and payment, inventory, and notification subscriptions | Passed local integration tests |
| F6 – Image Processing | Azurite upload, JPEG output, and thumbnail dimensions | Passed local end-to-end test |
| F7 – Scheduled Tasks | Low-stock query and daily sales summary | Passed local tests |
| F8 – Search Index Refresh | Supported/unsupported events, missing ID, duplicate event, and index upsert | Passed local tests |

## Azure cloud validation

| Component | Evidence | Status |
|---|---|---|
| Function deployment | All eight Functions were discovered and enabled | Passed |
| F1 – Book Search | PostgreSQL connection timed out; API returned HTTP 500 | Outstanding |
| F2 – Checkout | Cloud checkout accepted an order and persisted it | Passed |
| F3 – Payment | Payment authorization recorded in PostgreSQL | Passed |
| F4 – Inventory | Inventory reservation recorded; stock updated | Passed |
| F5 – Notifications | Notification log created with status `Simulated` | Passed; no real email sent |
| F6 – Image Processing | Event Grid webhook subscription validation returned HTTP 401 | Blocked; cloud delivery not verified |
| F7 – Scheduled Tasks | Daily schedule deployed; cloud execution evidence not yet captured | Pending |
| F8 – Search Index Refresh | Event Grid event updated Azure AI Search; duplicate did not create another document | Passed |

## Interpretation

The strongest cloud result is the F2–F5 checkout workflow, which was verified end-to-end across Azure Functions, Service Bus, and PostgreSQL. F8 was also verified in Azure using Event Grid and Azure AI Search.

Local tests passed for the eight function workflows. However, successful deployment does not prove every cloud integration is operational. F1 database connectivity, F6 Blob Trigger event delivery, and F7 scheduled cloud execution remain outstanding.

## Production hardening priorities

1. Resolve F1 Function App-to-PostgreSQL connectivity and verify an HTTP 200 response.
2. Resolve F6 Event Grid webhook validation, upload a new image, and verify the processed thumbnail.
3. Capture a successful F7 cloud timer execution.
4. Restrict database firewall access and review identity permissions.
5. Move secrets to managed identity/Key Vault patterns where supported.
6. Add transactional outbox handling, retry/DLQ monitoring, and payment/inventory compensation.
7. Review Azure resource costs and remove resources no longer needed.
