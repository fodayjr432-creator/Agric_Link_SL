"""Product listing repository with filtering helpers."""

from typing import Optional, List
from models.product import ProductListing
from repositories.base_repository import BaseRepository


class ListingRepository(BaseRepository[ProductListing]):
    def __init__(self):
        super().__init__(ProductListing)

    def get_by_farmer(self, farmer_id: str) -> List[ProductListing]:
        return [l for l in self.get_all() if l.farmer_id == farmer_id]

    def get_active(self) -> List[ProductListing]:
        return [l for l in self.get_all() if l.is_active]

    def get_available(self) -> List[ProductListing]:
        return [l for l in self.get_all() if l.is_available]

    def search_by_name(self, query: str) -> List[ProductListing]:
        q = query.lower()
        return [l for l in self.get_available() if q in l.product_name.lower()]

    def filter_by_category(self, category: str) -> List[ProductListing]:
        return [l for l in self.get_available() if l.category == category]

    def filter_by_location(self, location: str) -> List[ProductListing]:
        loc = location.lower()
        return [
            l for l in self.get_available()
            if loc in l.collection_location.lower()
        ]

    def filter_by_price(self, max_price: float) -> List[ProductListing]:
        return [l for l in self.get_available() if l.price_per_unit <= max_price]
