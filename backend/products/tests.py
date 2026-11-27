"""Products app tests."""
from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from core.exceptions import BusinessRuleError
from accounts.services import AccountService
from farmers.services import FarmerService
from products.services import ListingService


class ListingServiceTests(TestCase):
    def setUp(self):
        self.user = AccountService.register(
            "puser", "puser@example.com", "pass", "farmer",
            "+23277000060", "Product User", "Eastern",
        )
        FarmerService.create_profile(self.user.id, "Kenema", None, "Kenema")

    def test_create_and_update_listing(self):
        listing = ListingService.create_listing(
            self.user.id, "Cassava", "Tubers", 100, "kilograms", 2000,
            "Fresh cassava", "Makeni",
        )
        self.assertEqual(listing.quantity_available, 100)
        self.assertTrue(listing.is_active)

        updated = ListingService.update_listing(
            listing.id, self.user.id, price_per_unit=2500
        )
        self.assertEqual(updated.price_per_unit, 2500)

        deactivated = ListingService.deactivate_listing(listing.id, self.user.id)
        self.assertFalse(deactivated.is_active)

    def test_only_farmer_can_create_listing(self):
        buyer = AccountService.register(
            "pbuy", "pbuy@example.com", "pass", "buyer",
            "+23277000061", "Product Buyer", "Western Area Urban",
        )
        with self.assertRaises(Exception):
            ListingService.create_listing(
                buyer.id, "Rice", "Grains", 10, "bags", 5000, "Rice", "Freetown",
            )

    def test_non_owner_cannot_update(self):
        other = AccountService.register(
            "pother", "pother@example.com", "pass", "farmer",
            "+23277000062", "Other Farmer", "Northern",
        )
        FarmerService.create_profile(other.id, "Bo", None, "Bo")
        listing = ListingService.create_listing(
            self.user.id, "Rice", "Grains", 10, "bags", 5000, "Rice", "Freetown",
        )
        with self.assertRaises(BusinessRuleError):
            ListingService.update_listing(listing.id, other.id, price_per_unit=6000)

    def test_get_available_excludes_inactive_and_out_of_stock(self):
        ListingService.create_listing(
            self.user.id, "Rice", "Grains", 10, "bags", 5000, "Rice", "Freetown",
        )
        out_of_stock = ListingService.create_listing(
            self.user.id, "Beans", "Legumes", 5, "kilograms", 4000, "Beans", "Freetown",
        )
        out_of_stock.quantity_available = 0
        out_of_stock.save(update_fields=["quantity_available"])
        available = ListingService.get_available()
        self.assertEqual(len(available), 1)
        self.assertEqual(available[0].product_name, "Rice")

    def test_search_and_filters(self):
        ListingService.create_listing(
            self.user.id, "Sweet Potato", "Tubers", 20, "kilograms", 3000, "Potato", "Kenema",
        )
        ListingService.create_listing(
            self.user.id, "Groundnut", "Legumes", 15, "kilograms", 6000, "Groundnut", "Bo",
        )
        results = ListingService.search_by_name("potato")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].product_name, "Sweet Potato")

        grains = ListingService.filter_by_category("Grains")
        self.assertEqual(len(grains), 0)

        freetown = ListingService.filter_by_location("Freetown")
        self.assertEqual(len(freetown), 0)

        cheap = ListingService.filter_by_price(4000)
        self.assertTrue(all(p.price_per_unit <= 4000 for p in cheap))


class ProductAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = AccountService.register(
            "papi", "papi@example.com", "pass", "farmer",
            "+23277000063", "Product API", "Eastern",
        )
        FarmerService.create_profile(self.user.id, "Kenema", None, "Kenema")
        self.refresh = RefreshToken.for_user(self.user)
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {self.refresh.access_token}"
        )

    def test_create_listing_api(self):
        resp = self.client.post("/api/products/listings/", {
            "product_name": "Cassava", "category": "Tubers",
            "quantity_available": 100, "unit": "kilograms",
            "price_per_unit": 2000, "description": "Fresh cassava",
            "collection_location": "Makeni",
        }, format="json")
        self.assertEqual(resp.status_code, 201, resp.content)
        self.assertEqual(resp.data["product_name"], "Cassava")

    def test_list_available_api(self):
        self.client.post("/api/products/listings/", {
            "product_name": "Rice", "category": "Grains", "quantity_available": 10,
            "unit": "bags", "price_per_unit": 5000, "description": "Rice",
            "collection_location": "Freetown",
        }, format="json")
        resp = self.client.get("/api/products/listings/available/")
        self.assertEqual(resp.status_code, 200, resp.content)
        self.assertEqual(len(resp.data), 1)

    def test_my_listings_api(self):
        self.client.post("/api/products/listings/", {
            "product_name": "Rice", "category": "Grains", "quantity_available": 10,
            "unit": "bags", "price_per_unit": 5000, "description": "Rice",
            "collection_location": "Freetown",
        }, format="json")
        resp = self.client.get("/api/products/listings/mine/")
        self.assertEqual(resp.status_code, 200, resp.content)
        self.assertEqual(len(resp.data), 1)

    def test_buyer_cannot_create_listing_api(self):
        buyer = AccountService.register(
            "pbuy2", "pbuy2@example.com", "pass", "buyer",
            "+23277000064", "Product Buyer 2", "Western Area Urban",
        )
        refresh = RefreshToken.for_user(buyer)
        client = APIClient()
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {refresh.access_token}")
        resp = client.post("/api/products/listings/", {
            "product_name": "Rice", "category": "Grains", "quantity_available": 10,
            "unit": "bags", "price_per_unit": 5000, "description": "Rice",
            "collection_location": "Freetown",
        }, format="json")
        self.assertEqual(resp.status_code, 403, resp.content)
