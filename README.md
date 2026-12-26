# Azure Serverless Bookstore

**A cloud-native e-commerce backend built with Azure Functions, Azure Database for PostgreSQL, Azure Service Bus, Blob Storage, Event Grid, and Azure AI Search.**

This project demonstrates the design, implementation, deployment, and testing of an event-driven serverless bookstore application on Microsoft Azure.

## Project Overview

The Azure Serverless Bookstore provides REST APIs for retrieving books and submitting orders. It uses asynchronous event processing to coordinate payment authorization, inventory reservation, and customer notifications.

Additional capabilities include automated book-cover image processing, scheduled tasks, and search-index synchronization.

### Key Features

- Serverless application built with eight Azure Functions.
- REST APIs for book retrieval and order submission.
- PostgreSQL database for books, customers, orders, and order items.
- Event-driven order processing using Azure Service Bus.
- Automated image processing using Azure Blob Storage.
- Scheduled processing using Azure Functions Timer Trigger.
- Search indexing using Azure AI Search and Event Grid.
- Application monitoring and troubleshooting using Azure Application Insights and Log Analytics.

## Technology Stack

| Category             | Technology                                    |
| -------------------- | --------------------------------------------- |
| Cloud platform       | Microsoft Azure                               |
| Serverless compute   | Azure Functions v4                            |
| Programming language | Python                                        |
| Database             | Azure Database for PostgreSQL Flexible Server |
| Messaging            | Azure Service Bus                             |
| Object storage       | Azure Blob Storage                            |
| Event integration    | Azure Event Grid                              |
| Search               | Azure AI Search                               |
| Monitoring           | Application Insights / Log Analytics          |
| Development          | Visual Studio Code, Azure CLI, Git            |
| Testing              | PowerShell, Python                            |

## Architecture

The solution uses HTTP-triggered functions for customer-facing operations and event-driven functions for background processing.

```mermaid
flowchart TB
    Client["Bookstore Client / API Consumer"]

    subgraph Azure["Microsoft Azure"]
        subgraph Functions["Azure Functions - Python v4"]
            F1["F1: Get Books<br/>HTTP Trigger"]
            F2["F2: Submit Order<br/>HTTP Trigger"]
            F3["F3: Payment Processing<br/>Service Bus Trigger"]
            F4["F4: Inventory Reservation<br/>Service Bus Trigger"]
            F5["F5: Customer Notifications<br/>Service Bus Trigger"]
            F6["F6: Book Cover Processing<br/>Blob Trigger / Event Grid"]
            F7["F7: Daily Scheduled Tasks<br/>Timer Trigger"]
            F8["F8: Search Index Refresh<br/>Event Grid Trigger"]
        end

        DB[("Azure Database for<br/>PostgreSQL")]

        SB["Azure Service Bus<br/>order-events"]
        P["payment subscription"]
        I["inventory subscription"]
        N["notifications subscription"]

        Storage[("Azure Blob Storage")]
        Input["book-covers"]
        Output["processed-covers"]

        EG["Azure Event Grid"]
        Search[("Azure AI Search<br/>books-index")]

        Monitor["Application Insights<br/>and Log Analytics"]
    end

    Client --> F1
    Client --> F2

    F1 <--> DB
    F2 --> DB
    F2 --> SB

    SB --> P --> F3
    SB --> I --> F4
    SB --> N --> F5

    Input --> F6
    F6 --> Output

    EG --> F8
    F8 --> Search

    F7 --> DB

    Functions -.-> Monitor
```

## Azure Functions

| Function                    | Trigger           | Responsibility                       |
| --------------------------- | ----------------- | ------------------------------------ |
| F1 – Get Books              | HTTP              | Retrieve and search book information |
| F2 – Submit Order           | HTTP              | Validate and submit customer orders  |
| F3 – Payment Processing     | Service Bus       | Simulate payment authorization       |
| F4 – Inventory Reservation  | Service Bus       | Reserve book inventory               |
| F5 – Customer Notifications | Service Bus       | Simulate customer notifications      |
| F6 – Book Cover Processing  | Blob / Event Grid | Generate book-cover thumbnails       |
| F7 – Daily Scheduled Tasks  | Timer             | Execute scheduled bookstore tasks    |
| F8 – Search Index Refresh   | Event Grid        | Update Azure AI Search documents     |

**Implementation note:** Payment authorization and customer notifications are simulated. This project does not integrate a live payment gateway or production email/SMS provider.

## Azure Resources

| Resource                | Configuration        |
| ----------------------- | -------------------- |
| Resource Group          | cst8917-labs         |
| Function App            | 8917bookstorefapp    |
| PostgreSQL Server       | 8917psqlflexserv     |
| Database                | bookstore_db         |
| Storage Account         | 8917bookstorestg     |
| Service Bus Namespace   | cst8917bookstorebus  |
| Service Bus Topic       | order-events         |
| AI Search Service       | 8917bookstore-search |
| Search Index            | books-index          |
| Log Analytics Workspace | cst8917logworkspace  |

## Screenshots and Implementation Evidence

The following screenshots demonstrate the deployed Azure resources and successful application testing.

### Azure Function App

![Azure Function App](screenshots/01-function-app-overview.png)

![Deployed Azure Functions](screenshots/02-deployed-azure-functions.png)

### Database and Messaging

![PostgreSQL Books](screenshots/04a-postgresql-books.png)

![PostgreSQL Orders](screenshots/04b-postgresql-orders.png)

![Service Bus Topic](screenshots/05a-service-bus-topic.png)

![Service Bus Subscriptions](screenshots/05b-service-bus-subscriptions.png)

### Storage and Search

![Blob Input](screenshots/06a-blob-input-container.png)

![Processed Thumbnails](screenshots/06b-blob-processed-thumbnails.png)

![AI Search Index](screenshots/07a-ai-search-index.png)

![AI Search Results](screenshots/07b-ai-search-results.png)

### API Testing and Monitoring

![Successful Checkout](screenshots/08a-api-successful-checkout.png)

![Insufficient Stock](screenshots/08b-api-insufficient-stock.png)

![Unknown Customer](screenshots/08c-api-unknown-customer.png)

![Application Traces](screenshots/09a-application-traces.png)

## Testing Results

The application was tested locally and in the Azure environment.

### F2 API Validation Results

| Test Scenario       | Expected HTTP Status | Result |
| ------------------- | -------------------: | ------ |
| Successful checkout |                  202 | PASS   |
| Empty shopping cart |                  400 | PASS   |
| Invalid book ID     |                  404 | PASS   |
| Insufficient stock  |                  409 | PASS   |
| Unknown customer    |                  404 | PASS   |

### Additional Function Testing

- F1: Book retrieval and search tested.
- F3: Payment authorization processing tested.
- F4: Inventory reservation tested.
- F5: Customer notification processing tested.
- F6: Blob upload and thumbnail generation tested.
- F7: Scheduled function tested.
- F8: Search-index update and duplicate-event handling tested.

All eight functions were reported as successfully tested in Azure.

See [docs/TEST_RESULTS.md](docs/TEST_RESULTS.md) for detailed results.

## Deployment and Configuration

### Prerequisites

- Python compatible with the configured Azure Functions runtime.
- Azure CLI.
- Azure Functions Core Tools v4.
- Visual Studio Code.
- An Azure subscription.
- Git.

### Local Setup

Clone the repository:

```powershell
git clone https://github.com/pierreseminega/azure-serverless-bookstore.git

cd azure-serverless-bookstore
```

Create and activate a virtual environment:

```powershell
python -m venv .venv

.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

Configure local application settings using `local.settings.json`. Supply your own connection settings and credentials; never commit this file.

Run locally:

```powershell
func start
```

Deployment requires the appropriate Azure resources, application settings, and permissions.

## Security Considerations

- Keep API keys, database passwords, and connection strings outside source control.
- Exclude `.env` and `local.settings.json` from Git.
- Restrict PostgreSQL firewall access to trusted sources.
- Use managed identity and Azure Key Vault for production secrets management.
- Apply least-privilege access to Azure resources.
- Configure monitoring, retries, and dead-letter handling for production messaging workflows.

## Known Limitations and Future Improvements

The current implementation is a working academic and portfolio demonstration.

Potential production improvements include:

- Integrating a real payment gateway.
- Implementing real email/SMS notifications.
- Using managed identities and Azure Key Vault.
- Improving transaction consistency across database and messaging operations.
- Implementing more comprehensive retry and dead-letter handling.
- Adding automated CI/CD deployment through GitHub Actions.
- Adding authentication and authorization for customer-facing APIs.
- Restricting public database access.

## Technical Documentation

- [Final Technical Report](docs/CST8917_Azure_Serverless_Bookstore_Portfolio_Report.docx)
- [Test Results](docs/TEST_RESULTS.md)

## Learning Outcomes

This project provided practical experience in:

- Designing serverless cloud architectures.
- Developing and deploying Python Azure Functions.
- Integrating Azure managed services.
- Implementing event-driven processing.
- Managing relational databases in Azure.
- Troubleshooting cloud connectivity issues.
- Testing REST APIs and asynchronous functions.
- Monitoring and documenting cloud applications.

## Author

**Pierre Seminega**

Graduate Certificate – Cloud Development and Operations

Project: Azure Serverless Bookstore

GitHub: [pierreseminega](https://github.com/pierreseminega)

---

_Developed as a cloud computing academic project and extended into a practical Azure portfolio implementation._
