"""Product listing business service.

Owns create/update/deactivate of listings and the public read operations
(search/filter) used by the marketplace. Only farmers may create or modify
their own listings; stock rules match the prototype exactly.
"""
from django.db import transaction
from django.db.models import Q

from core.exceptions import BusinessRuleError
from core.audit import record_activity
from core.validators import require_non_empty, require_positive_number, require_non_negative_number
from .models import ProductListing, ProductCategory
from accounts.services import AccountService


class ListingService:
    @staticmethod
    def _resolve_category(category_name):
        """Resolve a category name to the ``product_categories`` reference row.

        The live schema stores a ``category_id`` foreign key, not a free-text
        category string. Unknown names are rejected rather than silently mapped.
        """
        name = require_non_empty(category_name, "category")
        category = ProductCategory.objects.filter(category_name__iexact=name).first()
        if category is None:
            raise BusinessRuleError(f"Category '{name}' does not exist")
        return category

    @staticmethod
    def _require_farmer_profile(user_id):
        from accounts.models import User
        user = AccountService.get_user(user_id)
        if user is None:
            raise BusinessRuleError(f"User with id {user_id} does not exist")
        if not user.is_active:
            raise BusinessRuleError(f"User {user.username} is deactivated")
        if not user.is_farmer():
            raise BusinessRuleError(
                f"User {user.username} ({user.role}) is not authorised for farmer operation"
            )
        profile = getattr(user, "farmer_profile", None)
        if profile is None:
            raise BusinessRuleError("Farmer profile not found")
        return profile

    @staticmethod
    @transaction.atomic
    def create_listing(user_id, product_name, category, quantity_available, unit,
                       price_per_unit, description, collection_location):
        profile = ListingService._require_farmer_profile(user_id)
        product_name = require_non_empty(product_name, "product_name")
        category_obj = ListingService._resolve_category(category)
        quantity_available = require_positive_number(quantity_available, "quantity_available")
        unit = require_non_empty(unit, "unit")
        price_per_unit = require_positive_number(price_per_unit, "price_per_unit")
        description = require_non_empty(description, "description")
        collection_location = require_non_empty(collection_location, "collection_location")

        listing = ProductListing.objects.create(
            farmer=profile,
            product_name=product_name,
            category=category_obj,
            quantity_available=quantity_available,
            unit=unit,
            price_per_unit=price_per_unit,
            description=description,
            collection_location=collection_location,
        )
        record_activity(profile.user_id, "listing_created", "product_listing", listing.id)
        return listing

    @staticmethod
    @transaction.atomic
    def update_listing(listing_id, user_id, **fields):
        profile = ListingService._require_farmer_profile(user_id)
        try:
            listing = ProductListing.objects.select_for_update().get(pk=listing_id)
        except ProductListing.DoesNotExist:
            raise BusinessRuleError(f"Listing {listing_id} not found")
        if listing.farmer_id != profile.id:
            raise BusinessRuleError("Farmer is not authorised to update this listing")

        writable = ["product_name", "category", "quantity_available", "unit",
                    "price_per_unit", "description", "collection_location", "is_active"]
        for key in writable:
            if key in fields and fields[key] is not None:
                val = fields[key]
                if key == "is_active":
                    val = bool(val)
                elif key == "category":
                    val = ListingService._resolve_category(val)
                elif key in ("quantity_available", "price_per_unit"):
                    val = require_positive_number(val, key)
                else:
                    val = require_non_empty(val, key)
                setattr(listing, key, val)
        listing.save()
        record_activity(profile.user_id, "listing_updated", "product_listing", listing.id)
        return listing

    @staticmethod
    @transaction.atomic
    def deactivate_listing(listing_id, user_id):
        return ListingService.update_listing(listing_id, user_id, is_active=False)

    @staticmethod
    def get_listing(listing_id):
        try:
            return ProductListing.objects.get(pk=listing_id)
        except ProductListing.DoesNotExist:
            return None

    @staticmethod
    def get_listings_by_farmer(user_id):
        from accounts.models import User
        user = AccountService.get_user(user_id)
        if user is None:
            return ProductListing.objects.none()
        profile = getattr(user, "farmer_profile", None)
        if profile is None:
            return ProductListing.objects.none()
        return ProductListing.objects.filter(farmer=profile)

    @staticmethod
    def get_available():
        return ProductListing.objects.filter(is_active=True, quantity_available__gt=0)

    @staticmethod
    def search_by_name(query):
        q = require_non_empty(query, "query")
        return ListingService.get_available().filter(product_name__icontains=q)

    @staticmethod
    def filter_by_category(category):
        category = require_non_empty(category, "category")
        return ListingService.get_available().filter(
            category__category_name__iexact=category
        )

    @staticmethod
    def filter_by_location(location):
        loc = require_non_empty(location, "location")
        return ListingService.get_available().filter(
            collection_location__icontains=loc
        )

    @staticmethod
    def filter_by_price(max_price):
        max_price = require_non_negative_number(max_price, "max_price")
        return ListingService.get_available().filter(price_per_unit__lte=max_price)
