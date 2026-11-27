"""Payment and escrow domain models."""

from typing import Optional
from .base import BaseEntity


class Payment(BaseEntity):
    """Simulated payment record associated with an order."""

    def __init__(
        self,
        id: str,
        payment_reference: str,
        order_id: str,
        amount: float,
        method: str,
        status: str = "Pending",
        held: bool = False,
        released: bool = False,
        confirmed_at: Optional[str] = None,
        released_at: Optional[str] = None,
    ):
        super().__init__(id)
        self.payment_reference = payment_reference
        self.order_id = order_id
        self.amount = amount
        self.method = method
        self.status = status
        self.held = held
        self.released = released
        self.confirmed_at = confirmed_at
        self.released_at = released_at

    def mark_held(self):
        if self.status != "Successful":
            raise ValueError("Only successful payments can be held in escrow")
        self.held = True
        self.touch()

    def mark_released(self):
        if not self.held:
            raise ValueError("Payment must be held before it can be released")
        if self.released:
            raise ValueError("Payment has already been released")
        from datetime import datetime, timezone
        self.released = True
        self.released_at = datetime.now(timezone.utc).isoformat()
        self.touch()
