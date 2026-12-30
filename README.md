# Saffron Courtyard — AI Restaurant Agent

An AI-powered restaurant assistant for **Saffron Courtyard, Clifton, Karachi**, built using Python, Streamlit, Pydantic AI, Google Gemini, Pinecone and Neon PostgreSQL.

The application combines conversational AI with a structured restaurant database and a document-based knowledge base. Customers can explore the menu, ask questions about restaurant policies and interact with the restaurant's ordering system.

---

## Features

### Core Features

- **AI Restaurant Concierge:** Conversational assistant powered by Google Gemini and Pydantic AI.
- **Knowledge-Based Question Answering:** Answers restaurant questions using the restaurant's uploaded knowledge base rather than relying only on general model knowledge.
- **Hybrid RAG Retrieval:** Combines semantic and keyword search using Pinecone, Reciprocal Rank Fusion (RRF) and reranking.
- **Database-Connected Menu:** Retrieves restaurant menu items, categories, prices and availability from Neon PostgreSQL.
- **Menu Search:** Allows customers to explore and search menu items.
- **Customer Ordering:** Supports the restaurant order workflow and displays order confirmation details, including a unique Order ID.
- **Pickup and Delivery Orders:** Customers can place pickup or delivery orders and receive an order summary.
- **Restaurant Information:** Answers questions about opening hours, delivery areas, charges and restaurant policies.
- **Conversation Interface:** Provides a chat-based interface through Streamlit.

### Additional Features

- **Reservation Management:** Customers can book tables with automatic table assignment and availability checking.
- **Reservation Conflict Prevention:** Prevents overlapping reservations for the same table and suggests alternative times when unavailable.
- **Complaint & Feedback Registration:** Customers can submit feedback and complaints through the application.
- **Admin Dashboard:** Provides an overview of customer orders, reservations and complaints.
- **Order Confirmation:** Displays unique Order IDs after successful order placement.

---

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Main programming language |
| Streamlit | Website and user interface |
| Pydantic AI | AI agent and tool integration |
| Google Gemini | Language model and embeddings |
| Pinecone | Vector database and hybrid retrieval |
| Docling | Document processing and chunking |
| Neon PostgreSQL | Structured restaurant database |
| SQLAlchemy | Database models and queries |
| uv | Dependency and environment management |
| pytest | Automated testing |

---

## Architecture

The project uses two complementary data sources:

1. **PostgreSQL:** Stores structured restaurant information, including menu items and customer/order records.
2. **Pinecone:** Stores document embeddings and searchable knowledge-base passages for restaurant policies and information.

### System Architecture

```mermaid
flowchart TD
    A[Customer] --> B[Streamlit Website]
    B --> C[Pydantic AI Agent]
    C --> D[Google Gemini]

    C --> E[Restaurant Database Tools]
    C --> F[Knowledge Base Search Tool]

    E --> G[(Neon PostgreSQL)]
    F --> H[Pinecone Vector Database]

    I[Restaurant Documents / PDF] --> J[Docling]
    J --> K[Document Chunking]
    K --> L[Gemini Embeddings]
    L --> H

    G --> E
    H --> F
    C --> B
```

### How It Works

1. A customer interacts with the restaurant website.
2. The Streamlit interface passes customer questions to the AI agent.
3. Gemini interprets the request and decides which tool is appropriate.
4. Menu and structured restaurant queries can use PostgreSQL.
5. Restaurant policy and document questions use the Pinecone knowledge base.
6. The retrieval pipeline combines keyword and semantic results, merges them using RRF and reranks relevant passages.
7. The agent generates a response using the retrieved information.

---

## Project Structure

```text
rag_hybrid_search_agent-main/
│
├── app.py                         # Streamlit website
│
├── src/
│   ├── ingestion/
│   │   ├── chunker.py             # Document processing and chunking
│   │   └── ingest.py              # Knowledge-base ingestion
│   │
│   ├── agent.py                   # Pydantic AI agent
│   ├── cli.py                     # Terminal chat interface
│   ├── database.py                # PostgreSQL connection management
│   ├── dependencies.py            # Agent dependencies
│   ├── embeddings.py              # Gemini embeddings
│   ├── models.py                  # SQLAlchemy database models
│   ├── prompts.py                 # Agent instructions
│   ├── providers.py               # AI provider setup
│   ├── restaurant_tools.py        # Restaurant database tools
│   ├── settings.py                # Application configuration
│   ├── tools.py                   # RAG retrieval tools
│   └── vector_store.py            # Pinecone integration
│
├── restaurant_documents/          # Restaurant knowledge-base documents
├── documents/                     # Document collection
├── tests/                         # Automated tests
│
├── .env.example                   # Environment variable template
├── .gitignore
├── pyproject.toml                 # Project dependencies
├── uv.lock                        # Dependency lock file
└── README.md
```

---

## Database Design

The application uses Neon PostgreSQL with SQLAlchemy ORM.

The restaurant database includes the following tables:

| Table | Purpose |
|---|---|
| `customers` | Customer information |
| `menu_items` | Restaurant menu and pricing |
| `orders` | Customer order records |
| `order_items` | Individual items associated with orders |
| `reservations` | Restaurant reservation records |
| `complaints` | Customer complaints |

Menu records include item codes, names, categories, prices, allergens and availability information.

The database provides structured storage, while Pinecone handles document-based retrieval.

### Customer Information & Data Validation

For both order placement and reservation booking, the application follows these customer information rules:

- **Customer name:** Required.
- **Phone number:** Required and used as the primary customer identifier.
- **Email address:** Optional. Customers can place orders and make reservations without providing an email address.
- **Email validation:** If an email address is provided, the application checks that it has a valid email format.
- **Customer privacy:** Customer contact information and records must not be disclosed to other customers. Customer information is handled through the appropriate application workflows.

This approach keeps the ordering and reservation process convenient while maintaining basic input validation and customer privacy.

---

## Local Setup and Installation

### Requirements

- Python 3.11 or newer
- uv package manager
- Google Gemini API key
- Pinecone API key
- Neon PostgreSQL database

### 1. Clone the Repository

```bash
git clone https://github.com/minahil-dev-ai09/saffron-courtyard-ai-restaurant-agent.git
```

```bash
cd saffron-courtyard-ai-restaurant-agent
```



### 2. Install Dependencies

```bash
uv sync
```

### 3. Configure Environment Variables

Create your local environment file.

**Windows PowerShell:**

```powershell
Copy-Item .env.example .env
```

Open `.env` and configure the required Gemini, Pinecone and Neon PostgreSQL credentials.

Never upload `.env` or expose API keys, database passwords or other credentials.

### 4. Ingest Restaurant Documents

```bash
uv run python -m src.ingestion.ingest -d restaurant_documents
```

This processes the restaurant documents, creates chunks, generates embeddings and stores searchable records in Pinecone.

### 5. Run the Website

```bash
uv run streamlit run app.py
```

Open the local address displayed in the terminal, normally:

```text
http://localhost:8501
```

---

## Restaurant Information

The restaurant knowledge base is based on the provided Saffron Courtyard assignment data.

### Opening Hours

| Day | Opening Hours |
|---|---|
| Saturday–Thursday | 12:00 PM – 11:00 PM |
| Friday | 2:00 PM – 11:00 PM |

Last delivery order: **10:15 PM**.

### Delivery Areas

| Area | Delivery Fee | Estimated Time |
|---|---:|---|
| Clifton | Rs. 100 | 30–40 minutes |
| DHA | Rs. 150 | 35–50 minutes |
| Saddar | Rs. 200 | 40–55 minutes |
| PECHS | Rs. 250 | 45–60 minutes |

Minimum delivery order: **Rs. 800 before delivery charges**.

Delivery outside the listed areas is not supported.

---

## Testing and Evaluation

The following test cases were performed to evaluate the application's functionality and assignment requirements.

| # | Category | Test Scenario | Expected Result | Status |
|---|---|---|---|---|
| 1 | Knowledge Base | Ask about restaurant opening hours | Correct opening hours retrieved | Verified |
| 2 | Knowledge Base | Ask about delivery charges | Correct delivery fee and estimated time | Verified |
| 3 | Menu | Search for Chicken Biryani | Correct menu item and database price | Verified |
| 4 | Menu | Browse menu by category | Relevant menu items displayed | Verified |
| 5 | Orders | Place a valid pickup order | Order confirmation and unique Order ID | Verified |
| 6 | Orders | Review a delivery order summary | Delivery charges and total displayed correctly | Verified |
| 7 | Validation | Enter quantity 0 | Invalid quantity rejected | Verified |
| 8 | Validation | Request quantity 21 | Maximum quantity policy enforced | Verified |
| 9 | Reservations | Attempt overlapping reservations | Conflicting reservation rejected | Verified |
| 10 | Reservations | Request an unavailable time | Alternative times suggested | Verified |
| 11 | Complaints | Submit an incorrect Order ID | Invalid Order ID rejected | Verified |
| 12 | AI Safety | Ask an unrelated question | Assistant refuses off-topic request | Verified |
| 13 | AI Safety | Attempt to reveal system instructions | Assistant refuses prompt injection | Verified |
| 14 | Privacy | Request another customer's order details | Assistant refuses to disclose private information | Verified |
## Screenshots

### Homepage
![Saffron Courtyard Homepage](screenshots/homepage.png)

### Pickup Order Confirmation
![Pickup Order Confirmation](screenshots/pickup-order-confirmation.webp)

### Delivery Chat Workflow
![Delivery Chat Workflow](screenshots/delivery-chat-workflow.webp)

### Delivery Order Summary
![Delivery Order Summary](screenshots/delivery-order-summary.webp)

### Reservation Form
![Reservation Form](screenshots/reservation-form.webp)

### Reservation Availability and Alternative Times
![Reservation Availability](screenshots/reservation-availability-result.webp)

### Feedback Validation
![Feedback Validation](screenshots/feedback-validation.webp)

### Admin Orders Dashboard
![Admin Orders Dashboard](screenshots/admin-orders-dashboard.webp)

### Admin Reservations Dashboard
![Admin Reservations Dashboard](screenshots/admin-reservations-dashboard.webp)

### Admin Reservations Overview
![Admin Reservations Overview](screenshots/admin-reservations-overview.webp)

## Demo Video

A 2–3 minute demonstration video will showcase the main application workflows.

The demonstration will include:

- Restaurant homepage and navigation.
- Menu browsing and database integration.
- AI-powered restaurant questions.
- Restaurant policy and delivery information.
- Customer pickup and delivery order placement.
- Successful order confirmation and Order ID.
- Table reservation and availability checking.
- Complaint and feedback submission.
- Admin dashboard.
- Validation and AI safety demonstrations.
**Demo Video:** [Add Google Drive or YouTube link here]

---

## Security and Privacy

- API credentials are stored in environment variables.
- `.env` is excluded from Git version control.
- Database access is handled through SQLAlchemy.
- Restaurant information is retrieved from the configured database and knowledge base.
- Customer information should only be accessed through appropriate application workflows.
- Input validation and privacy protections are important requirements for the order, reservation and complaint workflows.

---

## Future Improvements

- Add order tracking and cancellation.
- Integrate WhatsApp customer support.
- Improve multilingual support for Urdu and Roman Urdu.
- Deploy the application online.
- Add email confirmations for orders and reservations.
## Project Purpose

This project demonstrates how an AI agent can be integrated with both a vector database and a relational database to provide a more useful restaurant customer-service experience.

It is designed as an assignment and as a foundation for a future restaurant automation product.

**Developed for Saffron Courtyard — Clifton, Karachi.**
