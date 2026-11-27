"""Integration test: complete farmer-to-buyer transaction workflow."""

import sys, os
_PROTOTYPE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PROTOTYPE_DIR not in sys.path:
    sys.path.insert(0, _PROTOTYPE_DIR)

from services.authentication_service import AuthenticationService
from services.farmer_service import FarmerService
from services.buyer_service import BuyerService
from services.transporter_service import TransporterService
from services.marketplace_service import MarketplaceService
from services.order_service import OrderService
from services.payment_service import PaymentService
from services.delivery_service import DeliveryService
from services.reporting_service import ReportingService
from services.notification_service import NotificationService
from repositories.user_repository import UserRepository
from repositories.product_repository import ListingRepository
from repositories.order_repository import OrderRepository
from repositories.payment_repository import PaymentRepository
from repositories.delivery_repository import DeliveryRepository
from repositories.base_repository import BaseRepository
from validation.business_rules import BusinessRules
from models.market_price import MarketPrice
from models.notification import Notification, ActivityLog


def _wire():
    user_repo = UserRepository()
    listing_repo = ListingRepository()
    order_repo = OrderRepository()
    payment_repo = PaymentRepository()
    delivery_repo = DeliveryRepository()
    rules = BusinessRules(user_repo, listing_repo, order_repo, payment_repo)
    auth = AuthenticationService(user_repo, rules)
    farmer = FarmerService(user_repo, listing_repo, rules)
    buyer = BuyerService(user_repo, order_repo, rules)
    transporter = TransporterService(user_repo, rules)
    marketplace = MarketplaceService(listing_repo, user_repo)
    order = OrderService(order_repo, listing_repo, user_repo, rules)
    payment = PaymentService(payment_repo, order_repo, rules)
    delivery = DeliveryService(delivery_repo, user_repo, order_repo, rules)
    notif = NotificationService(BaseRepository(Notification), BaseRepository(ActivityLog))
    report = ReportingService(user_repo, listing_repo, order_repo, payment_repo, notif)
    return auth, farmer, buyer, transporter, marketplace, order, payment, delivery, notif, report, user_repo, listing_repo


def test_complete_transaction_workflow():
    (
        auth, farmer, buyer, transporter, marketplace, order, payment,
        delivery, notif, report, user_repo, listing_repo,
    ) = _wire()

    # 1. Register a farmer
    grower = auth.register("igrower", "grower@example.com", "pass", "farmer", "+23277000047", "Grower", "Eastern")
    assert grower.is_farmer()

    # 2. Register a buyer
    b = auth.register("ibuyer", "buyer@example.com", "pass", "buyer", "+23277000048", "Buyer", "Western Area Urban")
    assert b.is_buyer()

    # 3. Register a transporter
    t = auth.register("itrans", "trans@example.com", "pass", "transporter", "+23277000049", "Trans", "Northern")
    transporter.create_profile(t.id, "Truck", 1000.0, "All districts")

    # 4. Create a produce listing
    lst = farmer.create_listing(
        grower.id, "Rice", "Grains", 100, "kilograms", 5000, "Quality rice", "Kenema"
    )

    # 5. Find the produce through the marketplace
    listings = marketplace.get_available_listings()
    assert any(l.id == lst.id for l in listings)

    # 6. Place an order
    o = order.create_order(b.id, [{"listing_id": lst.id, "quantity": 10}])
    assert o.status == "Pending"
    assert o.total_value == 50000
    assert listing_repo.get(lst.id).quantity_available == 90

    # 7. Farmer accepts the order
    order.accept_order_item(o.id, o.items[0].id, grower.id)
    assert o.status == "Accepted"

    # 8. Simulate payment
    p = payment.initiate_payment(o.id, o.total_value, "Mobile Money")
    payment.simulate_payment_provider(p.id, True)
    assert p.status == "Successful"
    payment.hold_payment_escrow(p.id)
    assert p.held is True

    # 9. Assign a transporter
    d = delivery.create_delivery_request(o.id, "Kenema", "Freetown", 300.0)
    delivery.assign_transporter(d.id, t.id)
    assert d.status == "Assigned"

    # 10. Record collection and delivery
    delivery.schedule_pickup(d.id)
    delivery.mark_collected(d.id)
    delivery.mark_in_transit(d.id)
    delivery.mark_delivered(d.id)
    assert d.status == "Delivered"

    # 11. Confirm delivery -> advance order through fulfilment lifecycle
    order.transition_order_status(o.id, "Payment Pending")
    order.transition_order_status(o.id, "Paid")
    order.transition_order_status(o.id, "Processing")
    order.transition_order_status(o.id, "Ready for Collection")
    order.transition_order_status(o.id, "In Transit")
    order.transition_order_status(o.id, "Delivered")
    order.transition_order_status(o.id, "Completed")
    assert o.status == "Completed"

    # 12. Release simulated escrow
    payment.release_escrow(p.id, delivery_confirmed=True)
    assert p.released is True

    # 13. Verify consistency
    r = report.generate_report()
    assert r["completed_orders"] == 1
    assert r["total_recorded_sales"] == 50000
    assert r["total_successful_simulated_payments"] == 1
    assert r["total_active_listings"] == 1
    assert listing_repo.get(lst.id).quantity_available == 90


def test_failure_scenarios():
    (
        auth, farmer, buyer, transporter, marketplace, order, payment,
        delivery, notif, report, user_repo, listing_repo,
    ) = _wire()

    grower = auth.register("fgrower", "grower2@example.com", "pass", "farmer", "+23277000050", "Grower2", "Eastern")
    b = auth.register("bbuyer", "buyer2@example.com", "pass", "buyer", "+23277000051", "Buyer2", "Western Area Urban")
    lst = farmer.create_listing(grower.id, "Rice", "Grains", 5, "kilograms", 5000, "Rice", "Kenema")

    # insufficient stock
    try:
        order.create_order(b.id, [{"listing_id": lst.id, "quantity": 100}])
        assert False, "insufficient stock should fail"
    except Exception:
        pass

    # nonexistent product
    try:
        order.create_order(b.id, [{"listing_id": "nonexistent", "quantity": 1}])
        assert False, "nonexistent product should fail"
    except Exception:
        pass

    # failed payment
    o = order.create_order(b.id, [{"listing_id": lst.id, "quantity": 2}])
    p = payment.initiate_payment(o.id, o.total_value, "Mobile Money")
    payment.simulate_payment_provider(p.id, False)
    assert p.status == "Failed"

    # cancelled order
    order.cancel_order(o.id, b.id)
    assert o.status == "Cancelled"
