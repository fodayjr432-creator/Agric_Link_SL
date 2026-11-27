"""Tests for payment simulation, duplicate prevention, escrow."""

import sys, os
_PROTOTYPE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PROTOTYPE_DIR not in sys.path:
    sys.path.insert(0, _PROTOTYPE_DIR)

from services.authentication_service import AuthenticationService
from services.farmer_service import FarmerService
from services.order_service import OrderService
from services.payment_service import PaymentService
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
    payment = PaymentService(payment_repo, order_repo, rules)
    return auth, farmer, order, payment, user_repo, listing_repo, order_repo, payment_repo


def test_successful_payment_holds_escrow():
    auth, farmer, order, payment, user_repo, listing_repo, order_repo, payment_repo = _make_services()
    buyer = auth.register("bpay", "bpay@example.com", "pass", "buyer", "+23277000031", "BuyerPay", "Western Area Urban")
    grower = auth.register("fpay", "fpay@example.com", "pass", "farmer", "+23277000032", "GrowerPay", "Eastern")
    listing = farmer.create_listing(grower.id, "Rice", "Grains", 100, "bags", 5000, "Rice", "Kenema")
    o = order.create_order(buyer.id, [{"listing_id": listing.id, "quantity": 2}])

    p = payment.initiate_payment(o.id, o.total_value, "Mobile Money")
    assert p.status == "Pending"

    payment.simulate_payment_provider(p.id, True)
    assert p.status == "Successful"

    payment.hold_payment_escrow(p.id)
    assert p.held is True

    # release requires delivery confirmation
    try:
        payment.release_escrow(p.id, delivery_confirmed=False)
        assert False, "Escrow release requires delivery confirmation"
    except ValueError:
        pass

    payment.release_escrow(p.id, delivery_confirmed=True)
    assert p.released is True


def test_duplicate_payment_prevented():
    auth, farmer, order, payment, user_repo, listing_repo, order_repo, payment_repo = _make_services()
    buyer = auth.register("bpay2", "bpay2@example.com", "pass", "buyer", "+23277000033", "BuyerPay2", "Western Area Urban")
    grower = auth.register("fpay2", "fpay2@example.com", "pass", "farmer", "+23277000034", "GrowerPay2", "Eastern")
    listing = farmer.create_listing(grower.id, "Rice", "Grains", 100, "bags", 5000, "Rice", "Kenema")
    o = order.create_order(buyer.id, [{"listing_id": listing.id, "quantity": 2}])

    payment.initiate_payment(o.id, o.total_value, "Mobile Money")
    try:
        payment.initiate_payment(o.id, o.total_value, "Mobile Money")
        assert False, "Duplicate payment should be blocked"
    except Exception:
        pass


def test_failed_payment():
    auth, farmer, order, payment, user_repo, listing_repo, order_repo, payment_repo = _make_services()
    buyer = auth.register("bpay3", "bpay3@example.com", "pass", "buyer", "+23277000035", "BuyerPay3", "Western Area Urban")
    grower = auth.register("fpay3", "fpay3@example.com", "pass", "farmer", "+23277000036", "GrowerPay3", "Eastern")
    listing = farmer.create_listing(grower.id, "Rice", "Grains", 100, "bags", 5000, "Rice", "Kenema")
    o = order.create_order(buyer.id, [{"listing_id": listing.id, "quantity": 2}])

    p = payment.initiate_payment(o.id, o.total_value, "Mobile Money")
    payment.simulate_payment_provider(p.id, False)
    assert p.status == "Failed"
