"""Tests for farmer management and product listings."""

import sys, os
_PROTOTYPE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PROTOTYPE_DIR not in sys.path:
    sys.path.insert(0, _PROTOTYPE_DIR)

from services.authentication_service import AuthenticationService
from services.farmer_service import FarmerService
from repositories.user_repository import UserRepository
from repositories.product_repository import ListingRepository
from validation.business_rules import BusinessRules
from repositories.order_repository import OrderRepository
from repositories.payment_repository import PaymentRepository


def _make_farmer_services():
    user_repo = UserRepository()
    listing_repo = ListingRepository()
    order_repo = OrderRepository()
    payment_repo = PaymentRepository()
    rules = BusinessRules(user_repo, listing_repo, order_repo, payment_repo)
    auth = AuthenticationService(user_repo, rules)
    farmer = FarmerService(user_repo, listing_repo, rules)
    return auth, farmer, user_repo, listing_repo


def test_register_and_profile_farmer():
    auth, farmer, user_repo, _ = _make_farmer_services()
    user = auth.register("farm1", "farm1@example.com", "pass", "farmer", "+23277000009", "Farmer One", "Eastern")
    profile = farmer.create_profile(user.id, "Kailahun Village", 2.5, "Kailahun")
    assert profile.farm_location == "Kailahun Village"
    assert profile.farm_size_hectares == 2.5
    assert profile.community == "Kailahun"

    got = farmer.get_profile(user.id)
    assert got is not None
    assert got.farm_location == "Kailahun Village"


def test_only_farmer_can_create_listing():
    auth, farmer, user_repo, _ = _make_farmer_services()
    buyer = auth.register("buy1", "buy1@example.com", "pass", "buyer", "+23277000010", "Buyer One", "Western Area Urban")
    try:
        farmer.create_listing(
            buyer.id, "Rice", "Grains", 10, "bags", 5000, "Good rice", "Kailahun"
        )
        assert False, "Buyer should not create listing"
    except Exception:
        pass


def test_create_and_update_listing():
    auth, farmer, user_repo, _ = _make_farmer_services()
    user = auth.register("farm2", "farm2@example.com", "pass", "farmer", "+23277000011", "Farmer Two", "Northern")
    listing = farmer.create_listing(
        user.id, "Cassava", "Tubers", 100, "kilograms", 2000, "Fresh cassava", "Makeni"
    )
    assert listing.quantity_available == 100
    assert listing.is_active is True

    updated = farmer.update_listing(listing.id, user.id, price_per_unit=2500)
    assert updated.price_per_unit == 2500

    deactivated = farmer.deactivate_listing(listing.id, user.id)
    assert deactivated.is_active is False


def test_listing_stock_deduct_and_restock():
    auth, farmer, user_repo, listing_repo = _make_farmer_services()
    user = auth.register("farm3", "farm3@example.com", "pass", "farmer", "+23277000012", "Farmer Three", "Southern")
    listing = farmer.create_listing(
        user.id, "Maize", "Grains", 50, "bags", 3000, "Maize", "Bo"
    )
    listing.deduct_stock(20)
    assert listing.quantity_available == 30
    listing.restock(10)
    assert listing.quantity_available == 40

    try:
        listing.deduct_stock(100)
        assert False, "Should reject over-deduction"
    except ValueError:
        pass


def test_get_listings_by_farmer_and_active():
    auth, farmer, user_repo, listing_repo = _make_farmer_services()
    user = auth.register("farm4", "farm4@example.com", "pass", "farmer", "+23277000013", "Farmer Four", "Western Area Rural")
    farmer.create_listing(user.id, "Rice", "Grains", 10, "bags", 5000, "Rice", "Freetown")
    farmer.create_listing(user.id, "Beans", "Legumes", 5, "kilograms", 4000, "Beans", "Freetown")
    listings = farmer.get_listings_by_farmer(user.id)
    assert len(listings) == 2
    active = farmer.get_active_listings()
    assert len(active) == 2
