"""Tests for the Purchase Order API."""
from __future__ import annotations

from datetime import date

import pytest
from fastapi.testclient import TestClient

from app.main import app, get_repository
from app.schemas import PurchaseOrderStatus
from app.storage import PurchaseOrderRepository


@pytest.fixture()
def client() -> TestClient:
    """Return a test client wired to an isolated repository instance."""

    repo = PurchaseOrderRepository()
    app.dependency_overrides[get_repository] = lambda: repo
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def sample_payload() -> dict:
    """Return a representative payload for creating a purchase order."""

    return {
        "vendor": "Acme Supplies",
        "order_date": date.today().isoformat(),
        "currency": "USD",
        "notes": "Expedite delivery",
        "line_items": [
            {
                "sku": "SKU-001",
                "description": "Industrial bolts",
                "quantity": 10,
                "unit_price": 5.5,
            },
            {
                "sku": "SKU-002",
                "description": "Nuts",
                "quantity": 10,
                "unit_price": 1.25,
            },
        ],
    }


def test_healthcheck(client: TestClient) -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_and_retrieve_purchase_order(client: TestClient) -> None:
    response = client.post("/purchase-orders", json=sample_payload())
    assert response.status_code == 201
    data = response.json()
    assert data["vendor"] == "Acme Supplies"
    assert data["status"] == PurchaseOrderStatus.DRAFT.value
    assert pytest.approx(data["total_amount"]) == 10 * 5.5 + 10 * 1.25

    fetch_response = client.get(f"/purchase-orders/{data['id']}")
    assert fetch_response.status_code == 200
    assert fetch_response.json()["id"] == data["id"]


def test_list_purchase_orders(client: TestClient) -> None:
    payload = sample_payload()
    client.post("/purchase-orders", json=payload)
    payload["vendor"] = "Beta Manufacturing"
    client.post("/purchase-orders", json=payload)

    response = client.get("/purchase-orders")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert {po["vendor"] for po in data} == {"Acme Supplies", "Beta Manufacturing"}


def test_update_purchase_order(client: TestClient) -> None:
    create_response = client.post("/purchase-orders", json=sample_payload())
    po_id = create_response.json()["id"]

    update_payload = {"status": PurchaseOrderStatus.SUBMITTED.value, "notes": "Submitted for approval"}
    update_response = client.patch(f"/purchase-orders/{po_id}", json=update_payload)
    assert update_response.status_code == 200
    updated = update_response.json()
    assert updated["status"] == PurchaseOrderStatus.SUBMITTED.value
    assert updated["notes"] == "Submitted for approval"


def test_create_requires_line_items(client: TestClient) -> None:
    payload = sample_payload()
    payload["line_items"] = []

    response = client.post("/purchase-orders", json=payload)
    assert response.status_code == 422


def test_get_missing_purchase_order_returns_404(client: TestClient) -> None:
    response = client.get("/purchase-orders/999")
    assert response.status_code == 404


def test_update_requires_fields(client: TestClient) -> None:
    create_response = client.post("/purchase-orders", json=sample_payload())
    po_id = create_response.json()["id"]

    response = client.patch(f"/purchase-orders/{po_id}", json={})
    assert response.status_code == 422
