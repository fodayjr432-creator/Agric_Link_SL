"""Tests for marketplace browse, search, and filter."""

import sys, os
_PROTOTYPE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PROTOTYPE_DIR not in sys.path:
    sys.path.insert(0, _PROTOTYPE_DIR)

from services.authentication_service import AuthenticationService
from services.farmer_service import FarmerService
from services.marketplace_service import MarketplaceService
from repositories.user_repository import UserRepository
from repositories.product_repository import ListingRepository
from validation.business_rules import BusinessRules
from repositories.order_repository import OrderRepository
from repositories.payment_repository import PaymentRepository


def _make_services():
    user_repo = UserRepository()
    listing_repo = ListingRepository()
    order_repo = OrderRepository()
    payment_repo = PaymentRepository()
    rules = BusinessRules(user_repo, listing_repo, order_repo, payment_repo)
    auth = AuthenticationService(user_repo, rules)
    farmer = FarmerService(user_repo, listing_repo, rules)
    marketplace = MarketplaceService(listing_repo, user_repo)
    return auth, farmer, marketplace, user_repo, listing_repo


def test_marketplace_retrieves_farmer_listings():
    auth, farmer, marketplace, user_repo, listing_repo = _make_services()
    user = auth.register("fmkt", "fmkt@example.com", "pass", "farmer", "+23277000019", "Mkt Farmer", "Western Area Urban")
    farmer.create_listing(user.id, "Rice", "Grains", 10, "bags", 5000, "Rice", "Freetown")
    farmer.create_listing(user.id, "Cocoa", "Cocoa", 5, "kilograms", 12000, "Cocoa", "Kenema")

    listings = marketplace.get_available_listings()
    assert len(listings) == 2
    names = [l.product_name for l in listings]
    assert "Rice" in names
    assert "Cocoa" in names


def test_search_by_name():
    auth, farmer, marketplace, user_repo, listing_repo = _make_services()
    user = auth.register("fmkt2", "fmkt2@example.com", "pass", "farmer", "+23277000020", "Mkt Farmer 2", "Eastern")
    farmer.create_listing(user.id, "Sweet Potato", "Tubers", 20, "kilograms", 3000, "Potato", "Kenema")
    farmer.create_listing(user.id, "Groundnut", "Legumes", 15, "kilograms", 6000, "Groundnut", "Bo")

    results = marketplace.search_by_name("potato")
    assert len(results) == 1
    assert results[0].product_name == "Sweet Potato"


def test_filter_by_category_location_price():
    auth, farmer, marketplace, user_repo, listing_repo = _make_services()
    user = auth.register("fmkt3", "fmkt3@example.com", "pass", "farmer", "+23277000021", "Mkt Farmer 3", "Southern")
    farmer.create_listing(user.id, "Rice", "Grains", 10, "bags", 5000, "Rice", "Freetown")
    farmer.create_listing(user.id, "Cassava", "Tubers", 100, "kilograms", 2000, "Cassava", "Kenema")
    farmer.create_listing(user.id, "Maize", "Grains", 50, "bags", 3000, "Maize", "Freetown")

    grains = marketplace.filter_by_category("Grains")
    assert len(grains) == 2

    freetown = marketplace.filter_by_location("Freetown")
    assert len(freetown) == 2

    cheap = marketplace.filter_by_price(4000)
    prices = [l.price_per_unit for l in cheap]
    assert all(p <= 4000 for p in prices)

    # inactive listing should not appear
    listing = marketplace.get_listing(grains[0].id)
    farmer.deactivate_listing(listing.id, user.id)
    available = marketplace.get_available_listings()
    assert all(l.id != listing.id for l in available)
