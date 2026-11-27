"""Delivery and logistics domain models."""

from typing import Optional
from .base import BaseEntity


class Delivery(BaseEntity):
    """A delivery assignment for an order."""

    def __init__(
        self,
        id: str,
        delivery_reference: str,
        order_id: str,
        transporter_id: str,
        pickup_location: str,
        destination: str,
        status: str = "Pending Assignment",
        estimated_cost: float = 0.0,
        confirmed_at: Optional[str] = None,
    ):
        super().__init__(id)
        self.delivery_reference = delivery_reference
        self.order_id = order_id
        self.transporter_id = transporter_id
        self.pickup_location = pickup_location
        self.destination = destination
        self.status = status
        self.estimated_cost = estimated_cost
        self.confirmed_at = confirmed_at

    def transition_to(self, new_status: str):
        from config import VALID_DELIVERY_TRANSITIONS
        allowed = VALID_DELIVERY_TRANSITIONS.get(self.status, [])
        if new_status not in allowed:
            raise ValueError(
                f"Invalid delivery status transition from '{self.status}' to '{new_status}'"
            )
        self.status = new_status
        if new_status == "Delivered":
            from datetime import datetime, timezone
            self.confirmed_at = datetime.now(timezone.utc).isoformat()
        self.touch()
