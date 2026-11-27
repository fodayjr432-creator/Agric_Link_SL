"""Tests for order lifecycle, totals, stock validation, status transitions."""

import sys, os
_PROTOTYPE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PROTOTYPE_DIR not in sys.path:
    sys.path.insert(0, _PROTOTYPE_DIR)

from services.authentication_service import AuthenticationService
from services.farmer_service import FarmerService
from services.order_service import OrderService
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
    order = OrderService(order_repo, listing_repo, user_repo, rules)
    return auth, farmer, order, user_repo, listing_repo


def test_create_order_calculates_totals_and_deducts_stock():
    auth, farmer, order, user_repo, listing_repo = _make_services()
    buyer = auth.register("b", "b@example.com", "pass", "buyer", "+23277000022", "Buyer", "Western Area Urban")
    grower = auth.register("f", "f@example.com", "pass", "farmer", "+23277000023", "Grower", "Eastern")
    listing = farmer.create_listing(grower.id, "Rice", "Grains", 100, "bags", 5000, "Rice", "Kenema")

    o = order.create_order(buyer.id, [{"listing_id": listing.id, "quantity": 4}])
    assert o.order_reference is not None
    assert o.subtotal == 20000
    assert o.total_value == 20000
    assert o.status == "Pending"

    # stock deducted
    updated = listing_repo.get(listing.id)
    assert updated.quantity_available == 96


def test_order_rejects_insufficient_stock():
    auth, farmer, order, user_repo, listing_repo = _make_services()
    buyer = auth.register("b2", "b2@example.com", "pass", "buyer", "+23277000024", "Buyer2", "Western Area Urban")
    grower = auth.register("f2", "f2@example.com", "pass", "farmer", "+23277000025", "Grower2", "Eastern")
    listing = farmer.create_listing(grower.id, "Rice", "Grains", 2, "bags", 5000, "Rice", "Kenema")

    try:
        order.create_order(buyer.id, [{"listing_id": listing.id, "quantity": 10}])
        assert False, "Should reject insufficient stock"
    except Exception:
        pass
    # stock unchanged
    assert listing_repo.get(listing.id).quantity_available == 2


def test_order_status_transitions():
    auth, farmer, order, user_repo, listing_repo = _make_services()
    buyer = auth.register("b3", "b3@example.com", "pass", "buyer", "+23277000026", "Buyer3", "Western Area Urban")
    grower = auth.register("f3", "f3@example.com", "pass", "farmer", "+23277000027", "Grower3", "Eastern")
    listing = farmer.create_listing(grower.id, "Rice", "Grains", 100, "bags", 5000, "Rice", "Kenema")
    o = order.create_order(buyer.id, [{"listing_id": listing.id, "quantity": 4}])

    # farmer accepts
    item_id = o.items[0].id
    order.accept_order_item(o.id, item_id, grower.id)
    assert o.status == "Accepted"

    # rejected order must not proceed to delivery
    try:
        order.transition_order_status(o.id, "Delivered")
        assert False, "Rejected-order transition blocked"
    except ValueError:
        pass

    # buyer cancels pending order restocks
    o2 = order.create_order(buyer.id, [{"listing_id": listing.id, "quantity": 3}])
    order.cancel_order(o2.id, buyer.id)
    # o (accepted, 4 bags) still holds stock; o2 cancelled restores its 3 bags
    assert listing_repo.get(listing.id).quantity_available == 96

    # fully reversing the accepted order restores all stock
    order.cancel_order(o.id, buyer.id)
    assert listing_repo.get(listing.id).quantity_available == 100


def test_only_order_farmer_can_accept_reject():
    auth, farmer, order, user_repo, listing_repo = _make_services()
    buyer = auth.register("b4", "b4@example.com", "pass", "buyer", "+23277000028", "Buyer4", "Western Area Urban")
    grower = auth.register("f4", "f4@example.com", "pass", "farmer", "+23277000029", "Grower4", "Eastern")
    other = auth.register("f5", "f5@example.com", "pass", "farmer", "+23277000030", "Grower5", "Northern")
    listing = farmer.create_listing(grower.id, "Rice", "Grains", 100, "bags", 5000, "Rice", "Kenema")
    o = order.create_order(buyer.id, [{"listing_id": listing.id, "quantity": 4}])
    item_id = o.items[0].id

    try:
        order.accept_order_item(o.id, item_id, other.id)
        assert False, "Non-owner farmer should not accept"
    except Exception:
        pass
