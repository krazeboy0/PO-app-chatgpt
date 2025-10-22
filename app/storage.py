"""In-memory storage for purchase orders."""
from __future__ import annotations

from collections import OrderedDict
from itertools import count
from typing import List

from fastapi import HTTPException, status

from .schemas import PurchaseOrder, PurchaseOrderCreate, PurchaseOrderUpdate


class PurchaseOrderRepository:
    """A very small repository abstraction backed by an in-memory dictionary."""

    def __init__(self) -> None:
        self._purchase_orders: "OrderedDict[int, PurchaseOrder]" = OrderedDict()
        self._counter = count(1)

    def list(self) -> List[PurchaseOrder]:
        """Return all purchase orders in insertion order."""

        return list(self._purchase_orders.values())

    def create(self, payload: PurchaseOrderCreate) -> PurchaseOrder:
        """Persist a newly created purchase order and return it."""

        po_id = next(self._counter)
        total_amount = sum(item.total_price for item in payload.line_items)
        purchase_order = PurchaseOrder(
            id=po_id,
            vendor=payload.vendor,
            order_date=payload.order_date,
            currency=payload.currency,
            notes=payload.notes,
            status=payload.status,
            line_items=payload.line_items,
            total_amount=total_amount,
        )
        self._purchase_orders[po_id] = purchase_order
        return purchase_order

    def get(self, po_id: int) -> PurchaseOrder:
        """Return a single purchase order or raise 404 if missing."""

        try:
            return self._purchase_orders[po_id]
        except KeyError as exc:  # pragma: no cover - defensive branch
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Purchase order {po_id} was not found",
            ) from exc

    def update(self, po_id: int, payload: PurchaseOrderUpdate) -> PurchaseOrder:
        """Apply updates to a purchase order and return the modified instance."""

        purchase_order = self.get(po_id)
        updated = purchase_order.copy(
            update={
                "status": payload.status or purchase_order.status,
                "notes": payload.notes if payload.notes is not None else purchase_order.notes,
            }
        )
        self._purchase_orders[po_id] = PurchaseOrder(**updated.dict())
        return self._purchase_orders[po_id]

    def clear(self) -> None:
        """Remove all purchase orders (useful for testing)."""

        self._purchase_orders.clear()
        self._counter = count(1)


repository = PurchaseOrderRepository()
