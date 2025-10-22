# Purchase Order API

This project is a minimal Purchase Order (PO) management API built with [FastAPI](https://fastapi.tiangolo.com/).
It provides CRUD-style endpoints for creating, listing, retrieving, and updating purchase orders, making it a
solid starting point for a richer PO application.

## Features

- Create purchase orders with multiple line items.
- Retrieve an individual purchase order by its identifier.
- List all stored purchase orders.
- Update the status or notes of an existing purchase order.
- In-memory storage to keep the example lightweight while maintaining testability.

## Getting Started

### Prerequisites

- Python 3.11+

### Installation

Install the dependencies using `pip`:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Running the API

```bash
uvicorn app.main:app --reload
```

Once running, interact with the API via [http://localhost:8000/docs](http://localhost:8000/docs) to use the
interactive Swagger UI.

### Running the Tests

```bash
pytest
```

## Project Structure

```
app/
├── __init__.py
├── main.py        # FastAPI application and routes
├── schemas.py     # Pydantic models for request/response bodies
└── storage.py     # Simple in-memory repository implementation

tests/
└── test_purchase_orders.py
```

## Next Steps

- Persist purchase orders in a real database (e.g., PostgreSQL).
- Add authentication and authorization.
- Extend the domain model with approvals, attachments, and vendor integrations.
