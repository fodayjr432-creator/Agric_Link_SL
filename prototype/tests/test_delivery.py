"""Tests for delivery assignment, capacity, and confirmation."""

import sys, os
_PROTOTYPE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PROTOTYPE_DIR not in sys.path:
    sys.path.insert(0, _PROTOTYPE_DIR)

from services.authentication_service import AuthenticationService
from services.farmer_service import FarmerService
from services.order_service import OrderService
from services.delivery_service import DeliveryService
from services.transporter_service import TransporterService
from repositories.user_repository import UserRepository
from repositories.product_repository import ListingRepository
from validation.business_rules import BusinessRules
from repositories.order_repository import OrderRepository
from repositories.payment_repository import PaymentRepository
from repositories.delivery_repository import DeliveryRepository


def _make_services():
    user_repo = UserRepository()
    listing_repo = ListingRepository()
    order_repo = OrderRepository()
    payment_repo = PaymentRepository()
    delivery_repo = DeliveryRepository()
    rules = BusinessRules(user_repo, listing_repo, order_repo, payment_repo)
    auth = AuthenticationService(user_repo, rules)
    farmer = FarmerService(user_repo, listing_repo, rules)
    order = OrderService(order_repo, listing_repo, user_repo, rules)
    transporter = TransporterService(user_repo, rules)
    delivery = DeliveryService(delivery_repo, user_repo, order_repo, rules)
    return auth, farmer, order, transporter, delivery, user_repo, listing_repo


def test_transporter_assignment_and_capacity_check():
    auth, farmer, order, transporter, delivery, user_repo, listing_repo = _make_services()
    buyer = auth.register("bdel", "bdel@example.com", "pass", "buyer", "+23277000037", "BuyerDel", "Western Area Urban")
    grower = auth.register("fdel", "fdel@example.com", "pass", "farmer", "+23277000038", "GrowerDel", "Eastern")
    trans = auth.register("tdel", "tdel@example.com", "pass", "transporter", "+23277000039", "TransDel", "Northern")
    transporter.create_profile(trans.id, "Truck", 100.0, "Eastern")
    listing = farmer.create_listing(grower.id, "Rice", "Grains", 100, "kilograms", 5000, "Rice", "Kenema")
    o = order.create_order(buyer.id, [{"listing_id": listing.id, "quantity": 50}])

    d = delivery.create_delivery_request(o.id, "Kenema", "Freetown", 200.0)
    assert d.status == "Pending Assignment"

    delivery.assign_transporter(d.id, trans.id)
    assert d.status == "Assigned"
    assert d.transporter_id == trans.id
    assert trans.profile.availability_status == "busy"

    # capacity exceeded
    listing2 = farmer.create_listing(grower.id, "Cassava", "Tubers", 200, "kilograms", 2000, "Cassava", "Kenema")
    o2 = order.create_order(buyer.id, [{"listing_id": listing2.id, "quantity": 150}])
    d2 = delivery.create_delivery_request(o2.id, "Kenema", "Freetown", 200.0)
    try:
        delivery.assign_transporter(d2.id, trans.id)
        assert False, "Capacity should be exceeded"
    except ValueError:
        pass

    # unavailable transporter cannot be assigned
    trans2 = auth.register("tdel2", "tdel2@example.com", "pass", "transporter", "+23277000040", "TransDel2", "Southern")
    transporter.create_profile(trans2.id, "Bike", 50.0, "Southern")
    transporter.update_availability(trans2.id, "unavailable")
    o3 = order.create_order(buyer.id, [{"listing_id": listing.id, "quantity": 10}])
    d3 = delivery.create_delivery_request(o3.id, "Kenema", "Freetown", 200.0)
    try:
        delivery.assign_transporter(d3.id, trans2.id)
        assert False, "Unavailable transporter should not be assigned"
    except ValueError:
        pass


def test_delivery_status_transitions():
    auth, farmer, order, transporter, delivery, user_repo, listing_repo = _make_services()
    buyer = auth.register("bdel2", "bdel2@example.com", "pass", "buyer", "+23277000041", "BuyerDel2", "Western Area Urban")
    grower = auth.register("fdel2", "fdel2@example.com", "pass", "farmer", "+23277000042", "GrowerDel2", "Eastern")
    trans = auth.register("tdel3", "tdel3@example.com", "pass", "transporter", "+23277000043", "TransDel3", "Northern")
    transporter.create_profile(trans.id, "Truck", 100.0, "Eastern")
    listing = farmer.create_listing(grower.id, "Rice", "Grains", 100, "kilograms", 5000, "Rice", "Kenema")
    o = order.create_order(buyer.id, [{"listing_id": listing.id, "quantity": 50}])
    d = delivery.create_delivery_request(o.id, "Kenema", "Freetown", 200.0)
    delivery.assign_transporter(d.id, trans.id)

    delivery.schedule_pickup(d.id)
    assert d.status == "Pickup Scheduled"
    delivery.mark_collected(d.id)
    assert d.status == "Collected"
    delivery.mark_in_transit(d.id)
    assert d.status == "In Transit"
    delivery.mark_delivered(d.id)
    assert d.status == "Delivered"
    assert d.confirmed_at is not None

    # failed delivery frees transporter
    o3 = order.create_order(buyer.id, [{"listing_id": listing.id, "quantity": 10}])
    delivery2 = delivery.create_delivery_request(o3.id, "Kenema", "Freetown", 200.0)
    delivery.assign_transporter(delivery2.id, trans.id)
    delivery.mark_failed(delivery2.id)
    assert delivery2.status == "Failed"
    assert trans.profile.availability_status == "available"
