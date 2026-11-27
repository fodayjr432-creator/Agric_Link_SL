"""Agricultural product listing domain models."""

from typing import Optional
from .base import BaseEntity


class ProductListing(BaseEntity):
    """Agricultural produce listing created by a farmer."""

    def __init__(
        self,
        id: str,
        farmer_id: str,
        product_name: str,
        category: str,
        quantity_available: float,
        unit: str,
        price_per_unit: float,
        description: str,
        collection_location: str,
        is_active: bool = True,
    ):
        super().__init__(id)
        self.farmer_id = farmer_id
        self.product_name = product_name
        self.category = category
        self.quantity_available = quantity_available
        self.unit = unit
        self.price_per_unit = price_per_unit
        self.description = description
        self.collection_location = collection_location
        self.is_active = is_active

    def deactivate(self):
        self.is_active = False
        self.touch()

    def activate(self):
        self.is_active = True
        self.touch()

    def deduct_stock(self, quantity: float):
        if quantity < 0:
            raise ValueError("Deduction quantity must be non-negative")
        if quantity > self.quantity_available:
            raise ValueError(
                f"Insufficient stock: requested {quantity}, available {self.quantity_available}"
            )
        self.quantity_available -= quantity
        self.touch()

    def restock(self, quantity: float):
        if quantity < 0:
            raise ValueError("Restock quantity must be non-negative")
        self.quantity_available += quantity
        self.touch()

    @property
    def is_available(self) -> bool:
        return self.is_active and self.quantity_available > 0
