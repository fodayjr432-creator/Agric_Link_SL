"""Marketplace app tests."""
from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from accounts.services import AccountService
from farmers.services import FarmerService
from products.services import ListingService


class MarketplaceAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = AccountService.register(
            "muser", "muser@example.com", "pass", "farmer",
            "+23277000065", "Marketplace User", "Western Area Urban",
        )
        FarmerService.create_profile(self.user.id, "Freetown", None, "Freetown")
        ListingService.create_listing(
            self.user.id, "Rice", "Grains", 10, "bags", 5000, "Rice", "Freetown",
        )
        ListingService.create_listing(
            self.user.id, "Cocoa", "Cocoa", 5, "kilograms", 12000, "Cocoa", "Kenema",
        )
        self.refresh = RefreshToken.for_user(self.user)
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {self.refresh.access_token}"
        )

    def test_marketplace_listings(self):
        resp = self.client.get("/api/marketplace/listings/")
        self.assertEqual(resp.status_code, 200, resp.content)
        self.assertEqual(len(resp.data), 2)

    def test_search_by_name(self):
        resp = self.client.get("/api/marketplace/listings/?search=rice")
        self.assertEqual(resp.status_code, 200, resp.content)
        self.assertEqual(len(resp.data), 1)
        self.assertEqual(resp.data[0]["product_name"], "Rice")

    def test_filter_by_category(self):
        resp = self.client.get("/api/marketplace/listings/?category=Cocoa")
        self.assertEqual(resp.status_code, 200, resp.content)
        self.assertEqual(len(resp.data), 1)

    def test_filter_by_price(self):
        resp = self.client.get("/api/marketplace/listings/?max_price=4000")
        self.assertEqual(resp.status_code, 200, resp.content)
        self.assertEqual(len(resp.data), 0)

    def test_listing_detail(self):
        listing = ListingService.get_available().first()
        resp = self.client.get(f"/api/marketplace/listings/{listing.id}/")
        self.assertEqual(resp.status_code, 200, resp.content)
        self.assertEqual(resp.data["product_name"], listing.product_name)
        self.assertEqual(resp.data["farmer"]["username"], self.user.username)
        self.assertNotIn("email", resp.data["farmer"])
        self.assertNotIn("phone", resp.data["farmer"])
