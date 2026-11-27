"""Market price intelligence service."""

from typing import Optional, List
from config import generate_id, now_iso
from models.market_price import MarketPrice
from repositories.base_repository import BaseRepository


class MarketPriceService:
    def __init__(self, repo: BaseRepository):
        self.repo = repo

    def record_price(
        self,
        product_name: str,
        location: str,
        price_per_unit: float,
        observation_date: Optional[str] = None,
    ) -> MarketPrice:
        if observation_date is None:
            observation_date = now_iso()
        price = MarketPrice(
            id=generate_id("mkt_"),
            product_name=product_name,
            location=location,
            price_per_unit=price_per_unit,
            observation_date=observation_date,
        )
        self.repo.add(price)
        return price

    def get_current_prices(self) -> List[MarketPrice]:
        return self.repo.get_all()

    def get_prices_by_product(self, product_name: str) -> List[MarketPrice]:
        return [p for p in self.repo.get_all() if p.product_name == product_name]

    def get_prices_by_location(self, location: str) -> List[MarketPrice]:
        return [p for p in self.repo.get_all() if p.location == location]

    def compare_prices(self, product_name: str) -> dict:
        prices = self.get_prices_by_product(product_name)
        if not prices:
            return {"product": product_name, "locations": {}, "average": None}
        by_location = {}
        for p in prices:
            by_location.setdefault(p.location, []).append(p.price_per_unit)
        averages = {loc: sum(vals) / len(vals) for loc, vals in by_location.items()}
        all_vals = [p.price_per_unit for p in prices]
        return {
            "product": product_name,
            "locations": by_location,
            "average": sum(all_vals) / len(all_vals),
        }

    def calculate_average_price(self, product_name: str) -> Optional[float]:
        prices = self.get_prices_by_product(product_name)
        if not prices:
            return None
        return sum(p.price_per_unit for p in prices) / len(prices)
