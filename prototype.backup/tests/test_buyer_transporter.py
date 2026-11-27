"""Tests for buyer and transporter management."""

import sys, os
_PROTOTYPE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PROTOTYPE_DIR not in sys.path:
    sys.path.insert(0, _PROTOTYPE_DIR)

from services.authentication_service import AuthenticationService
from services.buyer_service import BuyerService
from services.transporter_service import TransporterService
from repositories.user_repository import UserRepository
from repositories.order_repository import OrderRepository
from validation.business_rules import BusinessRules
from repositories.product_repository import ListingRepository
from repositories.payment_repository import PaymentRepository


def _make_services():
    user_repo = UserRepository()
    listing_repo = ListingRepository()
    order_repo = OrderRepository()
    payment_repo = PaymentRepository()
    rules = BusinessRules(user_repo, listing_repo, order_repo, payment_repo)
    auth = AuthenticationService(user_repo, rules)
    buyer = BuyerService(user_repo, order_repo, rules)
    transporter = TransporterService(user_repo, rules)
    return auth, buyer, transporter, user_repo


def test_register_buyer_profile_individual_and_business():
    auth, buyer, transporter, user_repo = _make_services()
    u1 = auth.register("indi", "indi@example.com", "pass", "buyer", "+23277000014", "Individual Buyer", "Western Area Urban")
    p1 = buyer.create_profile(u1.id, "individual")
    assert p1.buyer_type == "individual"
    assert p1.business_name is None

    u2 = auth.register("biz", "biz@example.com", "pass", "buyer", "+23277000015", "Biz Buyer", "Eastern")
    p2 = buyer.create_profile(u2.id, "business", "AgroImport Ltd")
    assert p2.buyer_type == "business"
    assert p2.business_name == "AgroImport Ltd"


def test_transporter_profile_and_availability():
    auth, buyer, transporter, user_repo = _make_services()
    u = auth.register("trans", "trans@example.com", "pass", "transporter", "+23277000016", "Transporter One", "Northern")
    prof = transporter.create_profile(u.id, "Truck", 5000.0, "Northern, Eastern")
    assert prof.vehicle_capacity_kg == 5000.0
    assert prof.availability_status == "available"

    transporter.update_availability(u.id, "busy")
    assert prof.availability_status == "busy"

    avail = transporter.get_available_transporters()
    assert u not in avail


def test_search_buyers():
    auth, buyer, transporter, user_repo = _make_services()
    auth.register("zara", "zara@example.com", "pass", "buyer", "+23277000017", "Zara Kamara", "Eastern")
    auth.register("zane", "zane@example.com", "pass", "buyer", "+23277000018", "Zane Sesay", "Western Area Urban")
    results = buyer.search_buyers("zara")
    assert len(results) == 1
    assert results[0].full_name == "Zara Kamara"
