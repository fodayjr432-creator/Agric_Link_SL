"""Tests for market price intelligence and reporting."""

import sys, os
_PROTOTYPE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PROTOTYPE_DIR not in sys.path:
    sys.path.insert(0, _PROTOTYPE_DIR)

from services.market_price_service import MarketPriceService
from services.reporting_service import ReportingService
from services.notification_service import NotificationService
from repositories.base_repository import BaseRepository
from repositories.user_repository import UserRepository
from repositories.product_repository import ListingRepository
from repositories.order_repository import OrderRepository
from repositories.payment_repository import PaymentRepository
from models.market_price import MarketPrice
from models.notification import Notification, ActivityLog


def _make_price_service():
    repo = BaseRepository(MarketPrice)
    return MarketPriceService(repo)


def test_record_and_compare_prices():
    svc = _make_price_service()
    svc.record_price("Rice", "Freetown", 5000.0, "2026-01-01")
    svc.record_price("Rice", "Kenema", 5500.0, "2026-01-01")
    svc.record_price("Rice", "Bo", 4800.0, "2026-01-02")

    prices = svc.get_current_prices()
    assert len(prices) == 3

    comparison = svc.compare_prices("Rice")
    assert comparison["average"] is not None
    assert "Freetown" in comparison["locations"]

    avg = svc.calculate_average_price("Rice")
    assert abs(avg - 5100.0) < 0.01

    assert svc.calculate_average_price("Nonexistent") is None


def test_reporting_calculations():
    user_repo = UserRepository()
    listing_repo = ListingRepository()
    order_repo = OrderRepository()
    payment_repo = PaymentRepository()
    notif = NotificationService(BaseRepository(Notification), BaseRepository(ActivityLog))
    report = ReportingService(user_repo, listing_repo, order_repo, payment_repo, notif)

    # seed data
    from services.authentication_service import AuthenticationService
    from services.farmer_service import FarmerService
    from services.order_service import OrderService
    from services.payment_service import PaymentService
    from validation.business_rules import BusinessRules
    rules = BusinessRules(user_repo, listing_repo, order_repo, payment_repo)
    auth = AuthenticationService(user_repo, rules)
    farmer = FarmerService(user_repo, listing_repo, rules)
    order = OrderService(order_repo, listing_repo, user_repo, rules)
    payment = PaymentService(payment_repo, order_repo, rules)

    u1 = auth.register("f", "f@example.com", "pass", "farmer", "+23277000044", "F", "Eastern")
    u2 = auth.register("b", "b@example.com", "pass", "buyer", "+23277000045", "B", "Western Area Urban")
    u3 = auth.register("t", "t@example.com", "pass", "transporter", "+23277000046", "T", "Northern")
    listing = farmer.create_listing(u1.id, "Rice", "Grains", 100, "bags", 5000, "Rice", "Kenema")
    o = order.create_order(u2.id, [{"listing_id": listing.id, "quantity": 2}])
    order.accept_order_item(o.id, o.items[0].id, u1.id)
    order.transition_order_status(o.id, "Payment Pending")
    order.transition_order_status(o.id, "Paid")
    order.transition_order_status(o.id, "Processing")
    order.transition_order_status(o.id, "Ready for Collection")
    order.transition_order_status(o.id, "In Transit")
    order.transition_order_status(o.id, "Delivered")
    order.transition_order_status(o.id, "Completed")

    p = payment.initiate_payment(o.id, o.total_value, "Mobile Money")
    payment.simulate_payment_provider(p.id, True)
    payment.hold_payment_escrow(p.id)
    payment.release_escrow(p.id, delivery_confirmed=True)

    r = report.generate_report()
    assert r["total_registered_farmers"] == 1
    assert r["total_registered_buyers"] == 1
    assert r["total_transporters"] == 1
    assert r["total_orders"] == 1
    assert r["completed_orders"] == 1
    assert r["total_recorded_sales"] == o.total_value
    assert r["total_successful_simulated_payments"] == 1
