"""Payments app tests."""
from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from accounts.services import AccountService
from farmers.services import FarmerService
from products.services import ListingService
from orders.services import OrderService
from payments.services import PaymentService
from deliveries.models import Delivery
from django.utils import timezone
from deliveries.services import DeliveryService


class PaymentServiceTests(TestCase):
    def setUp(self):
        self.buyer = AccountService.register(
            "bpay", "bpay@example.com", "pass", "buyer",
            "+23277000031", "BuyerPay", "Western Area Urban",
        )
        self.grower = AccountService.register(
            "fpay", "fpay@example.com", "pass", "farmer",
            "+23277000032", "GrowerPay", "Eastern",
        )
        FarmerService.create_profile(self.grower.id, "Kenema", None, "Kenema")
        self.listing = ListingService.create_listing(
            self.grower.id, "Rice", "Grains", 100, "bags", 5000, "Rice", "Kenema",
        )
        self.order = OrderService.create_order(
            self.buyer.id, [{"listing_id": str(self.listing.id), "quantity": 2}]
        )
        OrderService.accept_order_item(
            self.order.id, self.order.items.first().id, self.grower.id
        )

    def test_successful_payment_holds_escrow(self):
        p = PaymentService.initiate_payment(
            self.order.id, self.order.total_value, "Mobile Money", self.buyer.id
        )
        self.assertEqual(p.status, "Pending")

        PaymentService.simulate_payment_provider(p.id, self.buyer.id, True)
        p.refresh_from_db()
        self.assertEqual(p.status, "Successful")

        PaymentService.hold_payment_escrow(p.id, self.buyer.id)
        p.refresh_from_db()
        self.assertTrue(p.held)

        # release requires delivery confirmation
        with self.assertRaises(ValueError):
            PaymentService.release_escrow(p.id, self.buyer.id)

        delivery = Delivery.objects.create(
            delivery_reference="DLV-TEST-ESCROW", order=self.order,
            pickup_location="Kenema", destination="Freetown", status="Delivered",
            confirmed_at=timezone.now(),
        )
        self.order.refresh_from_db()
        self.order.transition_to("Processing")
        self.order.transition_to("Ready for Collection")
        self.order.transition_to("In Transit")
        self.order.transition_to("Delivered")
        DeliveryService.confirm_delivery(delivery.id, self.buyer.id)

        PaymentService.release_escrow(p.id, self.buyer.id)
        p.refresh_from_db()
        self.assertTrue(p.released)
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, "Completed")

    def test_duplicate_payment_prevented(self):
        PaymentService.initiate_payment(
            self.order.id, self.order.total_value, "Mobile Money", self.buyer.id
        )
        with self.assertRaises(Exception):
            PaymentService.initiate_payment(
                self.order.id, self.order.total_value, "Mobile Money", self.buyer.id
            )

    def test_service_rejects_payment_action_by_different_buyer(self):
        p = PaymentService.initiate_payment(
            self.order.id, self.order.total_value, "Mobile Money", self.buyer.id
        )
        other = AccountService.register(
            "otherbuyerpay", "otherbuyerpay@example.com", "pass", "buyer",
            "+23277000083", "Other Buyer", "Northern",
        )
        with self.assertRaises(Exception):
            PaymentService.simulate_payment_provider(p.id, other.id, True)
        p.refresh_from_db()
        self.assertEqual(p.status, "Pending")

    def test_failed_payment(self):
        p = PaymentService.initiate_payment(
            self.order.id, self.order.total_value, "Mobile Money", self.buyer.id
        )
        PaymentService.simulate_payment_provider(p.id, self.buyer.id, False)
        p.refresh_from_db()
        self.assertEqual(p.status, "Failed")

    def test_refund_is_blocked_after_delivery_request(self):
        payment = PaymentService.initiate_payment(
            self.order.id, self.order.total_value, "Mobile Money", self.buyer.id
        )
        PaymentService.simulate_payment_provider(payment.id, self.buyer.id, True)
        DeliveryService.create_delivery_request(
            self.order.id, "Kenema", "Freetown", 100, self.buyer.id
        )
        with self.assertRaises(ValueError):
            PaymentService.refund_payment(payment.id, self.buyer.id)
        payment.refresh_from_db()
        self.assertEqual(payment.status, "Successful")

    def test_amount_must_match_order_total(self):
        with self.assertRaises(Exception):
            PaymentService.initiate_payment(
                self.order.id, self.order.total_value + 100, "Mobile Money", self.buyer.id
            )


class PaymentAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.buyer = AccountService.register(
            "bapi2", "bapi2@example.com", "pass", "buyer",
            "+23277000080", "Buyer API 2", "Western Area Urban",
        )
        self.grower = AccountService.register(
            "fapi2", "fapi2@example.com", "pass", "farmer",
            "+23277000081", "Grower API 2", "Eastern",
        )
        FarmerService.create_profile(self.grower.id, "Kenema", None, "Kenema")
        self.listing = ListingService.create_listing(
            self.grower.id, "Rice", "Grains", 100, "bags", 5000, "Rice", "Kenema",
        )
        order_service = OrderService()
        self.order = order_service.create_order(
            self.buyer.id, [{"listing_id": str(self.listing.id), "quantity": 2}]
        )
        OrderService.accept_order_item(
            self.order.id, self.order.items.first().id, self.grower.id
        )
        self.refresh = RefreshToken.for_user(self.buyer)
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {self.refresh.access_token}"
        )

    def test_initiate_payment_api(self):
        resp = self.client.post("/api/payments/", {
            "order_id": str(self.order.id),
            "amount": str(self.order.total_value),
            "method": "Mobile Money",
        }, format="json")
        self.assertEqual(resp.status_code, 201, resp.content)
        self.assertEqual(resp.data["status"], "Pending")

    def test_buyer_cannot_create_or_access_payment_for_another_buyer(self):
        other = AccountService.register(
            "otherpay", "otherpay@example.com", "pass", "buyer",
            "+23277000082", "Other Buyer", "Northern",
        )
        other_order = OrderService.create_order(
            other.id, [{"listing_id": str(self.listing.id), "quantity": 1}]
        )
        self.assertEqual(self.client.post("/api/payments/", {
            "order_id": str(other_order.id), "amount": str(other_order.total_value),
            "method": "Mobile Money",
        }, format="json").status_code, 404)

        own_payment = PaymentService.initiate_payment(
            self.order.id, self.order.total_value, "Mobile Money", self.buyer.id
        )
        other_token = RefreshToken.for_user(other)
        other_client = APIClient()
        other_client.credentials(HTTP_AUTHORIZATION=f"Bearer {other_token.access_token}")
        self.assertEqual(other_client.get(f"/api/payments/{own_payment.id}/").status_code, 404)
        self.assertEqual(other_client.post(
            f"/api/payments/{own_payment.id}/simulate/", {"success": True}, format="json"
        ).status_code, 404)

    def test_duplicate_payment_api(self):
        self.client.post("/api/payments/", {
            "order_id": str(self.order.id),
            "amount": str(self.order.total_value),
            "method": "Mobile Money",
        }, format="json")
        resp = self.client.post("/api/payments/", {
            "order_id": str(self.order.id),
            "amount": str(self.order.total_value),
            "method": "Mobile Money",
        }, format="json")
        self.assertEqual(resp.status_code, 400, resp.content)

    def test_simulate_and_escrow_api(self):
        self.client.post("/api/payments/", {
            "order_id": str(self.order.id),
            "amount": str(self.order.total_value),
            "method": "Mobile Money",
        }, format="json")
        # get payment id
        from payments.models import Payment
        payment = Payment.objects.get(order=self.order)
        resp = self.client.post(f"/api/payments/{payment.id}/simulate/", {"success": True}, format="json")
        self.assertEqual(resp.status_code, 200, resp.content)
        self.assertEqual(resp.data["status"], "Successful")

        resp = self.client.post(f"/api/payments/{payment.id}/hold/", format="json")
        self.assertEqual(resp.status_code, 200, resp.content)
        self.assertTrue(resp.data["held"])

        # release without delivery confirmation
        resp = self.client.post(f"/api/payments/{payment.id}/release/", {}, format="json")
        self.assertEqual(resp.status_code, 400, resp.content)

        resp = self.client.post(f"/api/payments/{payment.id}/release/", {"delivery_confirmed": True}, format="json")
        self.assertEqual(resp.status_code, 400, resp.content)
        delivery = Delivery.objects.create(
            delivery_reference="DLV-API-ESCROW", order=self.order,
            pickup_location="Kenema", destination="Freetown", status="Delivered",
            confirmed_at=timezone.now(),
        )
        self.order.refresh_from_db()
        self.order.transition_to("Processing")
        self.order.transition_to("Ready for Collection")
        self.order.transition_to("In Transit")
        self.order.transition_to("Delivered")
        confirm_response = self.client.post(
            f"/api/deliveries/{delivery.id}/confirm/", {}, format="json"
        )
        self.assertEqual(confirm_response.status_code, 200, confirm_response.content)
        resp = self.client.post(f"/api/payments/{payment.id}/release/", {}, format="json")
        self.assertEqual(resp.status_code, 200, resp.content)
        self.assertTrue(resp.data["released"])
