"""Marketplace service: browse, search, filter produce listings."""

from typing import Optional, List
from models.product import ProductListing
from repositories.product_repository import ListingRepository
from repositories.user_repository import UserRepository


class MarketplaceService:
    def __init__(self, listing_repo: ListingRepository, user_repo: UserRepository):
        self.listing_repo = listing_repo
        self.user_repo = user_repo

    def get_available_listings(self) -> List[ProductListing]:
        return self.listing_repo.get_available()

    def search_by_name(self, query: str) -> List[ProductListing]:
        return self.listing_repo.search_by_name(query)

    def filter_by_category(self, category: str) -> List[ProductListing]:
        return self.listing_repo.filter_by_category(category)

    def filter_by_location(self, location: str) -> List[ProductListing]:
        return self.listing_repo.filter_by_location(location)

    def filter_by_price(self, max_price: float) -> List[ProductListing]:
        from validation.validators import require_non_negative_number
        max_price = require_non_negative_number(max_price, "max_price")
        return self.listing_repo.filter_by_price(max_price)

    def get_listing(self, listing_id: str) -> Optional[ProductListing]:
        return self.listing_repo.get(listing_id)

    def get_farmer_for_listing(self, listing: ProductListing) -> Optional:
        return self.user_repo.get(listing.farmer_id)
