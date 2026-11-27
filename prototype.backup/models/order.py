"""Order and order item domain models."""

from typing import List, Optional
from .base import BaseEntity


class OrderItem(BaseEntity):
    """A single item within an order, referencing a produce listing."""

    def __init__(
        self,
        id: str,
        order_id: str,
        listing_id: str,
        farmer_id: str,
        quantity: float,
        unit_price: float,
    ):
        super().__init__(id)
        self.order_id = order_id
        self.listing_id = listing_id
        self.farmer_id = farmer_id
        self.quantity = quantity
        self.unit_price = unit_price

    @property
    def subtotal(self) -> float:
        return self.quantity * self.unit_price


class Order(BaseEntity):
    """An order placed by a buyer, containing one or more order items."""

    def __init__(
        self,
        id: str,
        order_reference: str,
        buyer_id: str,
        status: str = "Pending",
        subtotal: float = 0.0,
        total_value: float = 0.0,
    ):
        super().__init__(id)
        self.order_reference = order_reference
        self.buyer_id = buyer_id
        self.status = status
        self.subtotal = subtotal
        self.total_value = total_value
        self.items: List[OrderItem] = []

    def add_item(self, item: OrderItem):
        self.items.append(item)
        self.recalculate_totals()

    def recalculate_totals(self):
        self.subtotal = sum(item.subtotal for item in self.items)
        self.total_value = self.subtotal
        self.touch()

    def transition_to(self, new_status: str):
        from config import VALID_ORDER_TRANSITIONS
        allowed = VALID_ORDER_TRANSITIONS.get(self.status, [])
        if new_status not in allowed:
            raise ValueError(
                f"Invalid order status transition from '{self.status}' to '{new_status}'"
            )
        self.status = new_status
        self.touch()
