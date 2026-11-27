"""Reports app tests."""
from decimal import Decimal
from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from accounts.services import AccountService
from farmers.services import FarmerService
from products.services import ListingService
from orders.services import OrderService


class ReportsAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = AccountService.register(
            "admin", "admin@example.com", "pass", "administrator",
            "+23277000090", "Admin", "Western Area Urban",
        )
        self.refresh = RefreshToken.for_user(self.admin)
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {self.refresh.access_token}"
        )
        self.farmer = AccountService.register(
            "f", "f@example.com", "pass", "farmer",
            "+23277000091", "Farmer", "Eastern",
        )
        FarmerService.create_profile(self.farmer.id, "Kenema", None, "Kenema")
        self.buyer = AccountService.register(
            "b", "b@example.com", "pass", "buyer",
            "+23277000092", "Buyer", "Western Area Urban",
        )
        self.listing = ListingService.create_listing(
            self.farmer.id, "Rice", "Grains", 100, "bags", 5000, "Rice", "Kenema",
        )
        self.order_service = OrderService()

    def test_report_requires_admin(self):
        buyer = AccountService.register(
            "b2", "b2@example.com", "pass", "buyer",
            "+23277000093", "Buyer 2", "Western Area Urban",
        )
        refresh = RefreshToken.for_user(buyer)
        client = APIClient()
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {refresh.access_token}")
        resp = client.get("/api/reports/")
        self.assertEqual(resp.status_code, 403, resp.content)

    def test_generate_report(self):
        order_service = OrderService()
        order = order_service.create_order(
            self.buyer.id, [{"listing_id": str(self.listing.id), "quantity": 2}]
        )
        order = order_service.accept_order_item(
            order.id, order.items.first().id, self.farmer.id
        )
        order.transition_to("Payment Pending")
        order.transition_to("Paid")
        order.transition_to("Processing")
        order.transition_to("Ready for Collection")
        order.transition_to("In Transit")
        order.transition_to("Delivered")
        order.transition_to("Completed")

        resp = self.client.get("/api/reports/")
        self.assertEqual(resp.status_code, 200, resp.content)
        self.assertEqual(resp.data["total_registered_farmers"], 1)
        self.assertEqual(resp.data["total_registered_buyers"], 1)
        self.assertEqual(resp.data["completed_orders"], 1)
        self.assertEqual(resp.data["total_recorded_sales"], str(order.total_value))
