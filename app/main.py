"""FastAPI application that exposes the purchase order API."""
from __future__ import annotations

from typing import List

from fastapi import Depends, FastAPI, status

from .schemas import PurchaseOrder, PurchaseOrderCreate, PurchaseOrderUpdate
from .storage import PurchaseOrderRepository, repository

app = FastAPI(
    title="Purchase Order API",
    version="0.1.0",
    description="A minimal API for managing purchase orders.",
)


def get_repository() -> PurchaseOrderRepository:
    """Dependency that returns the shared repository instance."""

    return repository


@app.get("/", tags=["health"])
def healthcheck() -> dict[str, str]:
    """Simple health check endpoint."""

    return {"status": "ok"}


@app.get("/purchase-orders", response_model=List[PurchaseOrder], tags=["purchase-orders"])
def list_purchase_orders(repo: PurchaseOrderRepository = Depends(get_repository)) -> List[PurchaseOrder]:
    """Return every purchase order currently stored."""

    return repo.list()


@app.post(
    "/purchase-orders",
    response_model=PurchaseOrder,
    status_code=status.HTTP_201_CREATED,
    tags=["purchase-orders"],
)
def create_purchase_order(
    payload: PurchaseOrderCreate,
    repo: PurchaseOrderRepository = Depends(get_repository),
) -> PurchaseOrder:
    """Create a new purchase order and return it."""

    return repo.create(payload)


@app.get(
    "/purchase-orders/{purchase_order_id}",
    response_model=PurchaseOrder,
    tags=["purchase-orders"],
)
def get_purchase_order(
    purchase_order_id: int,
    repo: PurchaseOrderRepository = Depends(get_repository),
) -> PurchaseOrder:
    """Retrieve a specific purchase order."""

    return repo.get(purchase_order_id)


@app.patch(
    "/purchase-orders/{purchase_order_id}",
    response_model=PurchaseOrder,
    tags=["purchase-orders"],
)
def update_purchase_order(
    purchase_order_id: int,
    payload: PurchaseOrderUpdate,
    repo: PurchaseOrderRepository = Depends(get_repository),
) -> PurchaseOrder:
    """Apply partial updates to a purchase order."""

    return repo.update(purchase_order_id, payload)
