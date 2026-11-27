"""Market price intelligence domain model."""

from .base import BaseEntity


class MarketPrice(BaseEntity):
    """A manually recorded market price observation (test data)."""

    def __init__(
        self,
        id: str,
        product_name: str,
        location: str,
        price_per_unit: float,
        observation_date: str,
    ):
        super().__init__(id)
        self.product_name = product_name
        self.location = location
        self.price_per_unit = price_per_unit
        self.observation_date = observation_date
