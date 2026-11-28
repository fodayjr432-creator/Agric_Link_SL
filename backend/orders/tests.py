"""Orders app tests."""
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from threading import Barrier

from django.db import close_old_connections
from django.db.models.deletion import ProtectedError
from django.test import TestCase, TransactionTestCase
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

    def test_repeated_listing_quantities_are_aggregated_before_stock_check(self):
        listing = ListingService.create_listing(
            self.grower.id, "Small Lot", "Grains", 10, "bags", 100, "Lot", "Kenema",
        )
        with self.assertRaises(BusinessRuleError):
            OrderService.create_order(self.buyer.id, [
                {"listing_id": str(listing.id), "quantity": 6},
                {"listing_id": str(listing.id), "quantity": 6},
            ])
        listing.refresh_from_db()
        self.assertEqual(listing.quantity_available, 10)

    def test_listing_with_order_history_cannot_be_deleted(self):
        order = OrderService.create_order(
            self.buyer.id, [{"listing_id": str(self.listing.id), "quantity": 1}]
        )
        with self.assertRaises(ProtectedError):
            self.listing.delete()
        self.assertTrue(order.items.filter(listing=self.listing).exists())
        with self.assertRaises(ProtectedError):
            order.delete()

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

    def test_order_detail_is_scoped_to_buyer_and_related_farmer(self):
        buyer = self._buyer_client()
        created = buyer.post("/api/orders/", {
            "items": [{"listing_id": str(self.listing.id), "quantity": 1}],
        }, format="json")
        order_id = created.data["id"]

        other = AccountService.register(
            "otherbuyer", "otherbuyer@example.com", "pass", "buyer",
            "+23277000073", "Other Buyer", "Northern",
        )
        other_client = APIClient()
        other_token = RefreshToken.for_user(other)
        other_client.credentials(HTTP_AUTHORIZATION=f"Bearer {other_token.access_token}")
        self.assertEqual(other_client.get(f"/api/orders/{order_id}/").status_code, 404)
        self.assertEqual(buyer.get(f"/api/orders/{order_id}/").status_code, 200)
        self.assertEqual(self._grower_client().get(f"/api/orders/{order_id}/").status_code, 200)

    def test_generic_order_transition_route_is_not_available(self):
        order = OrderService.create_order(
            self.buyer.id, [{"listing_id": str(self.listing.id), "quantity": 1}]
        )
        response = self._buyer_client().post(
            f"/api/orders/{order.id}/transition/", {"new_status": "Completed"},
            format="json",
        )
        self.assertEqual(response.status_code, 404)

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


class InventoryConcurrencyTests(TransactionTestCase):
    reset_sequences = True

    def setUp(self):
        self.buyer1 = AccountService.register(
            "racebuyer1", "racebuyer1@example.com", "pass", "buyer",
            "+23277001001", "Buyer One", "Eastern",
        )
        self.buyer2 = AccountService.register(
            "racebuyer2", "racebuyer2@example.com", "pass", "buyer",
            "+23277001002", "Buyer Two", "Northern",
        )
        self.farmer = AccountService.register(
            "racefarmer", "racefarmer@example.com", "pass", "farmer",
            "+23277001003", "Farmer", "Eastern",
        )
        FarmerService.create_profile(self.farmer.id, "Kenema", None, "Kenema")
        self.listing = ListingService.create_listing(
            self.farmer.id, "Rice", "Grains", 10, "kilograms", 100, "Rice", "Kenema",
        )

    def test_simultaneous_orders_cannot_oversell_stock(self):
        barrier = Barrier(2)

        def place_order(buyer_id):
            close_old_connections()
            try:
                barrier.wait(timeout=10)
                OrderService.create_order(
                    buyer_id, [{"listing_id": str(self.listing.id), "quantity": 7}]
                )
                return "created"
            except BusinessRuleError:
                return "rejected"
            finally:
                close_old_connections()

        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(place_order, [self.buyer1.id, self.buyer2.id]))

        self.assertCountEqual(results, ["created", "rejected"])
        self.listing.refresh_from_db()
        self.assertEqual(self.listing.quantity_available, 3)

