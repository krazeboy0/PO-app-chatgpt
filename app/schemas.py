"""Data models for the Purchase Order application."""
from __future__ import annotations

from datetime import date
from enum import Enum
from typing import List

from pydantic import BaseModel, Field, PositiveFloat, PositiveInt, root_validator


class PurchaseOrderStatus(str, Enum):
    """Possible workflow states for a purchase order."""

    DRAFT = "draft"
    SUBMITTED = "submitted"
    APPROVED = "approved"
    FULFILLED = "fulfilled"
    CANCELLED = "cancelled"


class PurchaseOrderLineItem(BaseModel):
    """Represents a single line item in a purchase order."""

    sku: str = Field(..., description="Unique identifier for the SKU")
    description: str = Field(..., description="Human readable item description")
    quantity: PositiveInt = Field(..., description="Quantity requested")
    unit_price: PositiveFloat = Field(..., description="Price per unit")

    @property
    def total_price(self) -> float:
        """Return the total price for this line item."""

        return self.quantity * self.unit_price


class PurchaseOrderBase(BaseModel):
    """Common fields shared across PO payloads."""

    vendor: str = Field(..., description="Vendor responsible for fulfilling the order")
    order_date: date = Field(..., description="Date when the order was placed")
    currency: str = Field("USD", min_length=3, max_length=3, description="ISO currency code")
    notes: str | None = Field(
        default=None,
        description="Optional free-form notes for the purchasing team",
    )


class PurchaseOrderCreate(PurchaseOrderBase):
    """Payload accepted when creating a purchase order."""

    line_items: List[PurchaseOrderLineItem] = Field(..., min_items=1)
    status: PurchaseOrderStatus = PurchaseOrderStatus.DRAFT

    @root_validator
    def validate_line_items(cls, values: dict) -> dict:
        line_items: List[PurchaseOrderLineItem] = values.get("line_items", [])
        if not line_items:
            raise ValueError("A purchase order must contain at least one line item.")
        return values


class PurchaseOrder(PurchaseOrderBase):
    """A complete purchase order as stored by the API."""

    id: int
    status: PurchaseOrderStatus
    line_items: List[PurchaseOrderLineItem]
    total_amount: float

    class Config:
        orm_mode = True


class PurchaseOrderUpdate(BaseModel):
    """Payload accepted when updating a purchase order."""

    status: PurchaseOrderStatus | None = None
    notes: str | None = None

    @root_validator
    def validate_not_empty(cls, values: dict) -> dict:
        if not any(value is not None for value in values.values()):
            raise ValueError("At least one field must be provided for an update.")
        return values
