![Python](https://img.shields.io/badge/Python-3.14-blue)
![Microsoft Azure](https://img.shields.io/badge/Cloud-Microsoft%20Azure-0078D4)
![Architecture](https://img.shields.io/badge/Architecture-Serverless-success)
![Functions](https://img.shields.io/badge/Azure%20Functions-8-0078D4)

# Azure Serverless Bookstore

A cloud-based, event-driven e-commerce bookstore built with **Azure Functions, Python, PostgreSQL, Azure Service Bus, Azure Blob Storage, Azure Event Grid, and Azure AI Search**.

## Project Overview

This project modernizes an online bookstore using a serverless architecture. It supports book searches, order checkout, payment processing, inventory reservations, customer notifications, book-cover image processing, scheduled reporting, and search-index updates.

The project demonstrates cloud application development, event-driven integration, database management, serverless computing, testing, and Azure deployment.

## Architecture

<img width="4198" height="2280" alt="diagram" src="https://github.com/user-attachments/assets/559e67dd-de18-4e56-9634-e8af6de00227" />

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

## Documentation and Test Evidence

Explore the technical implementation and validation results:

- [Technical Implementation Report](docs/CST8917_Azure_Serverless_Bookstore_Portfolio_Report.docx)
- [Test Results and Cloud Validation](docs/TEST_RESULTS.md)

The report covers the architecture, eight Azure Functions, Azure integrations, deployment, security, cost considerations, testing, challenges, and lessons learned.

The test summary distinguishes successful local tests from verified Azure cloud tests and outstanding validation items.

## Project Status

Core application workflows and several Azure integrations have been implemented and tested. Remaining cloud validation items are documented in the project report.
