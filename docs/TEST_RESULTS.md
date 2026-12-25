# Test Results and Validation

**Project:** Azure Serverless Bookstore  
**Validation status:** All eight Functions have been reported as successfully tested in Azure, with the qualifications below.

This page distinguishes local functional tests from cloud integration evidence. The final cloud test updates include the F1 PostgreSQL firewall correction, successful F6 Blob-triggered thumbnail processing, successful F7 timer execution, and successful F8 search-index refresh.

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
| Function deployment | Azure Function App reported all eight main Functions deployed and available; an additional `get_book_by_id` endpoint is also deployed | Passed |
| F1 – Book Search | Initial PostgreSQL connection timeout was resolved by changing PostgreSQL server firewall settings; F1 was subsequently confirmed successful | **Passed** |
| F2 – Checkout | Valid checkout accepted and published an order event; empty cart returned HTTP 400; invalid book ID returned HTTP 404; insufficient stock returned HTTP 409; unknown customer returned HTTP 404 | **Passed – all five cloud scenarios** |
| F3 – Payment | Application Insights recorded payment authorization and PostgreSQL persisted an `Authorized` payment record | **Passed – simulated payment** |
| F4 – Inventory | Application Insights recorded successful inventory reservation with result `Reserved` | **Passed** |
| F5 – Notifications | Notification log created with status `Simulated` | **Passed – no real email/SMS sent** |
| F6 – Image Processing | Event Grid subscription `bookstore-f6-blob-subscription` was created; a new upload to `book-covers` triggered processing and a thumbnail was saved in `processed-covers` | **Passed – cloud end-to-end** |
| F7 – Scheduled Tasks | Daily timer function configured for 13:00 UTC; successful execution was confirmed | **Passed** |
| F8 – Search Index Refresh | `BookUpdated` event updated Azure AI Search; duplicate handling succeeded and the index retained five documents | **Passed** |

## Detailed cloud evidence and qualifications

### F1 – PostgreSQL firewall troubleshooting

The initial F1 cloud request failed because the Function App could not establish a connection to Azure Database for PostgreSQL. Application Insights showed a PostgreSQL connection timeout and the API returned HTTP 500. The cause was traced to the PostgreSQL server firewall configuration. After changing the firewall settings to permit the Function App's connection, F1 was tested successfully.

**Security note:** Do not leave PostgreSQL broadly accessible. Restrict firewall rules to the minimum required sources or use private networking where practical.

### F2–F5 – Checkout workflow

A valid cloud checkout was accepted and its event was processed by the Service Bus subscribers. F3 recorded payment status `Authorized`, F4 reported inventory reservation status `Reserved`, and F5 created a notification record with status `Simulated`.

The final cloud test cycle also verified the empty-cart response (HTTP 400) and invalid-book response (HTTP 404). The final Azure tests also confirmed that an order exceeding available stock returned HTTP 409 Conflict and an unknown customer returned HTTP 404 Not Found. Together with the valid checkout, empty-cart (HTTP 400), and invalid-book (HTTP 404) tests, all five F2 scenarios passed in Azure.

**Integration limitations:** Payment authorization is simulated; no live payment gateway or card data is used. F5 records a simulated notification and does not send a real email or SMS.

### F6 – Blob image processing

The Function App uses Flex Consumption and the Blob Trigger is configured with `source=EventGrid`. Initial webhook validation returned HTTP 401. The Blob extension system key and webhook endpoint setup were checked, and the Event Grid subscription `bookstore-f6-blob-subscription` was created for BlobCreated events in the `book-covers` container. A new image was uploaded after subscription creation, and the generated thumbnail was confirmed in `processed-covers`. This verifies the cloud trigger and processing path end-to-end.

### F7 – Timer

The deployed schedule is `0 0 13 * * *` (13:00 UTC daily). The user confirmed that F7 executed successfully in Azure. Local low-stock and daily sales-summary tests also passed.

### F8 – Search index refresh

The `BookUpdated` event for book ID 2 updated the corresponding Azure AI Search document. Duplicate-event handling did not create another document, and the index retained five documents.

## Overall interpretation

All eight Functions have now been reported as successfully tested in Azure. F2 has passed all five cloud scenarios: valid checkout, empty cart, invalid book, insufficient stock, and unknown customer. The main checkout workflow demonstrates asynchronous processing across HTTP Functions, Service Bus, and PostgreSQL. The additional cloud workflows validate Blob Storage/Event Grid image processing, scheduled execution, and Azure AI Search refresh.

The results should not be interpreted as production certification. In particular, F2's insufficient-stock and unknown-customer negative paths should be repeated in Azure if full cloud edge-case coverage is required. Payment and notification integrations remain simulated.

## Production hardening priorities

1. Restrict PostgreSQL firewall access to required sources; consider private networking.
3. Replace simulated payment and notification integrations only if real providers are required and approved.
4. Add a transactional outbox for reliable order-event publication.
5. Monitor Service Bus retries and dead-letter queues; define compensation for payment/inventory failures.
6. Monitor Event Grid delivery and F7 timer execution.
7. Use managed identities and Key Vault where supported; review least-privilege permissions.
8. Review Azure Cost Management and remove resources no longer required.
