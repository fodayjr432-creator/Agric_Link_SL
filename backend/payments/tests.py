"""Payments app tests."""
from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from accounts.services import AccountService
from farmers.services import FarmerService
from products.services import ListingService
from orders.services import OrderService
from payments.services import PaymentService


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

    def test_successful_payment_holds_escrow(self):
        p = PaymentService.initiate_payment(self.order.id, self.order.total_value, "Mobile Money")
        self.assertEqual(p.status, "Pending")

        PaymentService.simulate_payment_provider(p.id, True)
        p.refresh_from_db()
        self.assertEqual(p.status, "Successful")

        PaymentService.hold_payment_escrow(p.id)
        p.refresh_from_db()
        self.assertTrue(p.held)

        # release requires delivery confirmation
        with self.assertRaises(ValueError):
            PaymentService.release_escrow(p.id, delivery_confirmed=False)

        PaymentService.release_escrow(p.id, delivery_confirmed=True)
        p.refresh_from_db()
        self.assertTrue(p.released)

    def test_duplicate_payment_prevented(self):
        PaymentService.initiate_payment(self.order.id, self.order.total_value, "Mobile Money")
        with self.assertRaises(Exception):
            PaymentService.initiate_payment(self.order.id, self.order.total_value, "Mobile Money")

    def test_failed_payment(self):
        p = PaymentService.initiate_payment(self.order.id, self.order.total_value, "Mobile Money")
        PaymentService.simulate_payment_provider(p.id, False)
        p.refresh_from_db()
        self.assertEqual(p.status, "Failed")

    def test_amount_must_match_order_total(self):
        with self.assertRaises(Exception):
            PaymentService.initiate_payment(
                self.order.id, self.order.total_value + 100, "Mobile Money"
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
        self.assertEqual(resp.status_code, 200, resp.content)
        self.assertTrue(resp.data["released"])
