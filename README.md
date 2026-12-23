# Azure Serverless Bookstore

A cloud-based, event-driven e-commerce bookstore built with **Azure Functions, Python, PostgreSQL, Azure Service Bus, Azure Blob Storage, Azure Event Grid, and Azure AI Search**.

## Project Overview

This project modernizes an online bookstore using a serverless architecture. It supports book searches, order checkout, payment processing, inventory reservations, customer notifications, book-cover image processing, scheduled reporting, and search-index updates.

The project demonstrates cloud application development, event-driven integration, database management, serverless computing, testing, and Azure deployment.

## Architecture

flowchart TB
Client["Bookstore Client / API Consumer"]

    subgraph Azure["Microsoft Azure - Serverless Bookstore"]
        subgraph Functions["Azure Functions - Python"]
            F1["F1 - Book Search<br/>HTTP Trigger"]
            F2["F2 - Checkout<br/>HTTP Trigger"]
            F3["F3 - Payment Processing<br/>Service Bus Trigger"]
            F4["F4 - Inventory Reservation<br/>Service Bus Trigger"]
            F5["F5 - Customer Notifications<br/>Service Bus Trigger"]
            F6["F6 - Book Cover Processing<br/>Blob Trigger - Event Grid Source"]
            F7["F7 - Scheduled Tasks<br/>Timer Trigger"]
            F8["F8 - Search Index Refresh<br/>Event Grid Trigger"]
        end

        DB[("Azure Database for PostgreSQL<br/>Bookstore Database")]

        SB["Azure Service Bus<br/>Topic: order-events"]
        SUB1["Subscription: payment"]
        SUB2["Subscription: inventory"]
        SUB3["Subscription: notifications"]

        BlobIn[("Azure Blob Storage<br/>book-covers")]
        BlobOut[("Azure Blob Storage<br/>processed-covers")]
        BlobEvents["Storage Event Grid Events<br/>BlobCreated"]

        CustomEG["Custom Event Grid Topic<br/>Bookstore Events"]

        Search[("Azure AI Search<br/>books-index")]

        Monitor["Application Insights<br/>Monitoring and Diagnostics"]
    end

    Client -->|"HTTP: Search Books"| F1
    Client -->|"HTTP: Submit Order"| F2

    F1 -->|"Read books"| DB
    F2 -->|"Save order and items"| DB
    F2 -->|"Publish order event"| SB

    SB --> SUB1
    SB --> SUB2
    SB --> SUB3

    SUB1 --> F3
    SUB2 --> F4
    SUB3 --> F5

    F3 -->|"Save payment result"| DB
    F4 -->|"Reserve stock and update order"| DB
    F5 -->|"Save notification log"| DB

    BlobIn -->|"Blob created"| BlobEvents
    BlobEvents --> F6
    F6 -->|"Write resized image"| BlobOut

    F7 -->|"Scheduled queries and reports"| DB

    CustomEG -->|"BookCreated / BookUpdated"| F8
    F8 -->|"Retrieve book details"| DB
    F8 -->|"Upsert book document"| Search

    F1 -.-> Monitor
    F2 -.-> Monitor
    F3 -.-> Monitor
    F4 -.-> Monitor
    F5 -.-> Monitor
    F6 -.-> Monitor
    F7 -.-> Monitor
    F8 -.-> Monitor

### Architecture Highlights

- **HTTP-based operations:** F1 and F2 handle book searches and customer checkout.
- **Event-driven order processing:** Azure Service Bus distributes order events to payment, inventory, and notification functions.
- **Image processing:** Blob Storage events trigger automatic book-cover processing.
- **Scheduled operations:** F7 performs low-stock checks and daily sales reporting.
- **Search synchronization:** Event Grid triggers F8 to update Azure AI Search.
- **Monitoring:** Application Insights collects function execution telemetry.

Note: Customer email notifications are simulated in this implementation.

## Eight Azure Functions

| Function                  | Trigger           | Responsibility                       |
| ------------------------- | ----------------- | ------------------------------------ |
| F1 – Book Search          | HTTP              | Retrieve and search books            |
| F2 – Checkout             | HTTP              | Validate and submit orders           |
| F3 – Payment              | Service Bus       | Simulate payment authorization       |
| F4 – Inventory            | Service Bus       | Reserve book inventory               |
| F5 – Notifications        | Service Bus       | Generate order confirmations         |
| F6 – Image Processing     | Blob / Event Grid | Resize and process book covers       |
| F7 – Scheduled Tasks      | Timer             | Low-stock checks and sales summaries |
| F8 – Search Index Refresh | Event Grid        | Update Azure AI Search               |

## Technology Stack

- **Language:** Python
- **Cloud:** Microsoft Azure
- **Compute:** Azure Functions (Flex Consumption)
- **Database:** Azure Database for PostgreSQL – Flexible Server
- **Messaging:** Azure Service Bus
- **Object Storage:** Azure Blob Storage
- **Event Integration:** Azure Event Grid
- **Search:** Azure AI Search
- **Monitoring:** Application Insights
- **Development:** Visual Studio Code, Azure CLI, Git, Docker, Azurite

## Testing and Validation

The project includes local unit, integration, and end-to-end tests, as well as Azure cloud validation.

- Local tests validated the eight function workflows.
- Azure checkout and Service Bus processing were tested end-to-end.
- Payment authorization, inventory reservation, and notification records were verified in PostgreSQL.
- Azure Event Grid successfully triggered the search-index refresh function.
- Azure AI Search updates and duplicate-event handling were verified.

**Outstanding cloud validation:** The Blob Trigger subscription encountered an HTTP 401 webhook-validation error. The cloud timer execution also remains to be confirmed. These items are documented as outstanding rather than claimed as successful.

Customer notifications are simulated; the project does not send real emails.

## Security Considerations

- Secrets and connection strings are supplied through environment variables and Azure application settings.
- Local configuration files containing credentials are excluded from version control.
- Database access uses encrypted connections.
- Production recommendations include managed identities, Azure Key Vault, least-privilege access, and restricted network rules.

## Running Locally

1. Install Python, Azure Functions Core Tools, PostgreSQL, and Docker.
2. Clone this repository.
3. Create and activate a Python virtual environment.
4. Install dependencies from `requirements.txt`.
5. Configure local environment variables using the example configuration file.
6. Start the local database and required emulators.
7. Run the Azure Functions host locally.

Never commit actual `.env` files, `local.settings.json`, passwords, API keys, or connection strings.

## Learning Outcomes

This project demonstrates practical experience with:

- Designing and implementing serverless applications.
- Building event-driven, asynchronous workflows.
- Integrating Azure PaaS services.
- Implementing database transactions and idempotent processing.
- Testing and debugging distributed cloud applications.
- Monitoring Azure Functions through Application Insights.
- Evaluating security, performance, scalability, and cost.

## Project Status

Core application workflows and several Azure integrations have been implemented and tested. Remaining cloud validation items are documented in the project report.
