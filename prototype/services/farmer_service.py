"""Farmer management service: profiles and produce listings."""

from typing import Optional, List
from config import generate_id
from models.user import FarmerProfile, User
from models.product import ProductListing
from repositories.user_repository import UserRepository
from repositories.product_repository import ListingRepository
from validation.validators import require_non_empty, require_positive_number, ValidationError
from validation.business_rules import BusinessRules, BusinessRuleError


class FarmerService:
    def __init__(
        self,
        user_repo: UserRepository,
        listing_repo: ListingRepository,
        rules: BusinessRules,
    ):
        self.user_repo = user_repo
        self.listing_repo = listing_repo
        self.rules = rules

    def create_profile(
        self,
        user_id: str,
        farm_location: str,
        farm_size_hectares: Optional[float] = None,
        community: Optional[str] = None,
    ) -> FarmerProfile:
        user = self.rules.require_active_user(user_id)
        self.rules.require_farmer(user)
        farm_location = require_non_empty(farm_location, "farm_location")

        profile = FarmerProfile(
            id=generate_id("farmerprof_"),
            user_id=user_id,
            farm_location=farm_location,
            farm_size_hectares=farm_size_hectares,
            community=community,
        )
        setattr(user, "profile", profile)
        return profile

    def update_profile(
        self,
        user_id: str,
        farm_location: Optional[str] = None,
        farm_size_hectares: Optional[float] = None,
        community: Optional[str] = None,
    ) -> FarmerProfile:
        user = self.rules.require_active_user(user_id)
        self.rules.require_farmer(user)
        profile = getattr(user, "profile", None)
        if profile is None:
            raise BusinessRuleError("Farmer profile not found")
        if farm_location is not None:
            profile.farm_location = require_non_empty(farm_location, "farm_location")
        if farm_size_hectares is not None:
            profile.farm_size_hectares = require_positive_number(
                farm_size_hectares, "farm_size_hectares"
            )
        if community is not None:
            profile.community = require_non_empty(community, "community")
        profile.touch()
        return profile

    def get_profile(self, user_id: str) -> Optional[FarmerProfile]:
        user = self.user_repo.get(user_id)
        if user is None:
            return None
        return getattr(user, "profile", None)

    def create_listing(
        self,
        farmer_id: str,
        product_name: str,
        category: str,
        quantity_available: float,
        unit: str,
        price_per_unit: float,
        description: str,
        collection_location: str,
    ) -> ProductListing:
        user = self.rules.require_active_user(farmer_id)
        self.rules.require_farmer(user)
        product_name = require_non_empty(product_name, "product_name")
        category = require_non_empty(category, "category")
        quantity_available = require_positive_number(quantity_available, "quantity_available")
        unit = require_non_empty(unit, "unit")
        price_per_unit = require_positive_number(price_per_unit, "price_per_unit")
        description = require_non_empty(description, "description")
        collection_location = require_non_empty(collection_location, "collection_location")

        listing = ProductListing(
            id=generate_id("lst_"),
            farmer_id=farmer_id,
            product_name=product_name,
            category=category,
            quantity_available=quantity_available,
            unit=unit,
            price_per_unit=price_per_unit,
            description=description,
            collection_location=collection_location,
        )
        self.listing_repo.add(listing)
        return listing

    def update_listing(
        self,
        listing_id: str,
        farmer_id: str,
        product_name: Optional[str] = None,
        category: Optional[str] = None,
        quantity_available: Optional[float] = None,
        unit: Optional[str] = None,
        price_per_unit: Optional[float] = None,
        description: Optional[str] = None,
        collection_location: Optional[str] = None,
        is_active: Optional[bool] = None,
    ) -> ProductListing:
        listing = self.listing_repo.get(listing_id)
        if listing is None:
            raise BusinessRuleError(f"Listing {listing_id} not found")
        if listing.farmer_id != farmer_id:
            raise BusinessRuleError("Farmer is not authorised to update this listing")

        if product_name is not None:
            listing.product_name = require_non_empty(product_name, "product_name")
        if category is not None:
            listing.category = require_non_empty(category, "category")
        if quantity_available is not None:
            listing.quantity_available = require_positive_number(quantity_available, "quantity_available")
        if unit is not None:
            listing.unit = require_non_empty(unit, "unit")
        if price_per_unit is not None:
            listing.price_per_unit = require_positive_number(price_per_unit, "price_per_unit")
        if description is not None:
            listing.description = require_non_empty(description, "description")
        if collection_location is not None:
            listing.collection_location = require_non_empty(collection_location, "collection_location")
        if is_active is not None:
            listing.is_active = is_active
        listing.touch()
        self.listing_repo.update(listing)
        return listing

    def deactivate_listing(self, listing_id: str, farmer_id: str) -> ProductListing:
        return self.update_listing(listing_id, farmer_id, is_active=False)

    def get_listing(self, listing_id: str) -> Optional[ProductListing]:
        return self.listing_repo.get(listing_id)

    def get_listings_by_farmer(self, farmer_id: str) -> List[ProductListing]:
        return self.listing_repo.get_by_farmer(farmer_id)

    def get_active_listings(self) -> List[ProductListing]:
        return self.listing_repo.get_available()
