"""Buyer app tests."""
from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from accounts.services import AccountService
from buyers.services import BuyerService


class BuyerServiceTests(TestCase):
    def test_create_profile_individual_and_business(self):
        u1 = AccountService.register(
            "indi", "indi@example.com", "pass", "buyer",
            "+23277000014", "Individual Buyer", "Western Area Urban",
        )
        p1 = BuyerService.create_profile(u1.id, "individual")
        self.assertEqual(p1.buyer_type, "individual")
        self.assertEqual(p1.business_name, "")

        u2 = AccountService.register(
            "biz", "biz@example.com", "pass", "buyer",
            "+23277000015", "Biz Buyer", "Eastern",
        )
        p2 = BuyerService.create_profile(u2.id, "business", "AgroImport Ltd")
        self.assertEqual(p2.buyer_type, "business")
        self.assertEqual(p2.business_name, "AgroImport Ltd")

    def test_only_buyer_can_create_profile(self):
        farmer = AccountService.register(
            "f", "f@example.com", "pass", "farmer",
            "+23277000011", "Farmer", "Northern",
        )
        with self.assertRaises(Exception):
            BuyerService.create_profile(farmer.id, "individual")


class BuyerAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = AccountService.register(
            "bapi", "bapi@example.com", "pass", "buyer",
            "+23277000057", "Buyer API", "Western Area Urban",
        )
        self.refresh = RefreshToken.for_user(self.user)
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {self.refresh.access_token}"
        )

    def test_create_profile_api(self):
        resp = self.client.post("/api/buyers/profile/", {
            "buyer_type": "business", "business_name": "AgroImport Ltd",
        }, format="json")
        self.assertEqual(resp.status_code, 201, resp.content)
        self.assertEqual(resp.data["buyer_type"], "business")

    def test_order_history_empty(self):
        resp = self.client.get("/api/buyers/orders/")
        self.assertEqual(resp.status_code, 200, resp.content)
        self.assertEqual(resp.data, [])
