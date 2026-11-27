"""Orders app tests."""
from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from core.exceptions import BusinessRuleError
from accounts.services import AccountService
from farmers.services import FarmerService
from products.services import ListingService
from orders.services import OrderService


class OrderServiceTests(TestCase):
    def setUp(self):
        self.buyer = AccountService.register(
            "b", "b@example.com", "pass", "buyer",
            "+23277000022", "Buyer", "Western Area Urban",
        )
        self.grower = AccountService.register(
            "f", "f@example.com", "pass", "farmer",
            "+23277000023", "Grower", "Eastern",
        )
        FarmerService.create_profile(self.grower.id, "Kenema", None, "Kenema")
        self.listing = ListingService.create_listing(
            self.grower.id, "Rice", "Grains", 100, "bags", 5000, "Rice", "Kenema",
        )

    def test_create_order_calculates_totals_and_deducts_stock(self):
        order = OrderService.create_order(
            self.buyer.id, [{"listing_id": str(self.listing.id), "quantity": 4}]
        )
        self.assertEqual(order.subtotal, 20000)
        self.assertEqual(order.total_value, 20000)
        self.assertEqual(order.status, "Pending")
        self.listing.refresh_from_db()
        self.assertEqual(self.listing.quantity_available, 96)

    def test_order_rejects_insufficient_stock(self):
        listing2 = ListingService.create_listing(
            self.grower.id, "Rice2", "Grains", 2, "bags", 5000, "Rice", "Kenema",
        )
        with self.assertRaises(Exception):
            OrderService.create_order(
                self.buyer.id, [{"listing_id": str(listing2.id), "quantity": 10}]
            )
        listing2.refresh_from_db()
        self.assertEqual(listing2.quantity_available, 2)

    def test_only_buyer_can_create_order(self):
        with self.assertRaises(Exception):
            OrderService.create_order(
                self.grower.id, [{"listing_id": str(self.listing.id), "quantity": 1}]
            )

    def test_order_status_transitions_and_restock(self):
        order = OrderService.create_order(
            self.buyer.id, [{"listing_id": str(self.listing.id), "quantity": 4}]
        )
        item_id = order.items.first().id
        OrderService.accept_order_item(order.id, item_id, self.grower.id)
        order.refresh_from_db()
        self.assertEqual(order.status, "Accepted")

        # buyer cancels pending order restocks
        order2 = OrderService.create_order(
            self.buyer.id, [{"listing_id": str(self.listing.id), "quantity": 3}]
        )
        OrderService.cancel_order(order2.id, self.buyer.id)
        self.listing.refresh_from_db()
        self.assertEqual(self.listing.quantity_available, 96)

        # fully reversing accepted order restores all stock
        OrderService.cancel_order(order.id, self.buyer.id)
        self.listing.refresh_from_db()
        self.assertEqual(self.listing.quantity_available, 100)

    def test_only_order_farmer_can_accept(self):
        other = AccountService.register(
            "f2", "f2@example.com", "pass", "farmer",
            "+23277000029", "Grower2", "Northern",
        )
        FarmerService.create_profile(other.id, "Bo", None, "Bo")
        order = OrderService.create_order(
            self.buyer.id, [{"listing_id": str(self.listing.id), "quantity": 4}]
        )
        item_id = order.items.first().id
        with self.assertRaises(BusinessRuleError):
            OrderService.accept_order_item(order.id, item_id, other.id)


class OrderAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.buyer = AccountService.register(
            "bapi", "bapi@example.com", "pass", "buyer",
            "+23277000070", "Buyer API", "Western Area Urban",
        )
        self.grower = AccountService.register(
            "fapi", "fapi@example.com", "pass", "farmer",
            "+23277000071", "Grower API", "Eastern",
        )
        FarmerService.create_profile(self.grower.id, "Kenema", None, "Kenema")
        self.listing = ListingService.create_listing(
            self.grower.id, "Rice", "Grains", 100, "bags", 5000, "Rice", "Kenema",
        )
        self.buyer_refresh = RefreshToken.for_user(self.buyer)
        self.grower_refresh = RefreshToken.for_user(self.grower)

    def _buyer_client(self):
        client = APIClient()
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.buyer_refresh.access_token}")
        return client

    def _grower_client(self):
        client = APIClient()
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.grower_refresh.access_token}")
        return client

    def test_create_order_api(self):
        client = self._buyer_client()
        resp = client.post("/api/orders/", {
            "items": [{"listing_id": str(self.listing.id), "quantity": 4}],
        }, format="json")
        self.assertEqual(resp.status_code, 201, resp.content)
        self.assertEqual(resp.data["subtotal"], "20000.00")
        self.assertEqual(resp.data["status"], "Pending")

    def test_insufficient_stock_api(self):
        client = self._buyer_client()
        resp = client.post("/api/orders/", {
            "items": [{"listing_id": str(self.listing.id), "quantity": 1000}],
        }, format="json")
        self.assertEqual(resp.status_code, 400, resp.content)

    def test_accept_and_cancel_api(self):
        client = self._buyer_client()
        resp = client.post("/api/orders/", {
            "items": [{"listing_id": str(self.listing.id), "quantity": 4}],
        }, format="json")
        order_id = resp.data["id"]
        item_id = resp.data["items"][0]["id"]

        grower = self._grower_client()
        resp = grower.post(f"/api/orders/{order_id}/items/{item_id}/accept/")
        self.assertEqual(resp.status_code, 200, resp.content)
        self.assertEqual(resp.data["status"], "Accepted")

        # non-owner farmer cannot accept
        other = AccountService.register(
            "f3", "f3@example.com", "pass", "farmer",
            "+23277000072", "Grower3", "Northern",
        )
        FarmerService.create_profile(other.id, "Bo", None, "Bo")
        other_refresh = RefreshToken.for_user(other)
        client2 = APIClient()
        client2.credentials(HTTP_AUTHORIZATION=f"Bearer {other_refresh.access_token}")
        resp = client2.post(f"/api/orders/{order_id}/items/{item_id}/accept/")
        self.assertEqual(resp.status_code, 400, resp.content)
