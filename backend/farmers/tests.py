"""Farmer app tests (profile management)."""
from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from accounts.services import AccountService
from farmers.services import FarmerService


class FarmerServiceTests(TestCase):
    def test_create_profile(self):
        user = AccountService.register(
            "farm1", "farm1@example.com", "pass", "farmer",
            "+23277000009", "Farmer One", "Eastern",
        )
        profile = FarmerService.create_profile(
            user.id, "Kailahun Village", 2.5, "Kailahun"
        )
        self.assertEqual(profile.farm_location, "Kailahun Village")
        self.assertEqual(profile.farm_size_hectares, 2.5)
        self.assertEqual(profile.community, "Kailahun")

        got = FarmerService.get_profile(user.id)
        self.assertIsNotNone(got)
        self.assertEqual(got.farm_location, "Kailahun Village")

    def test_only_farmer_can_create_profile(self):
        buyer = AccountService.register(
            "buy1", "buy1@example.com", "pass", "buyer",
            "+23277000010", "Buyer One", "Western Area Urban",
        )
        with self.assertRaises(Exception):
            FarmerService.create_profile(
                buyer.id, "Kailahun Village", 2.5, "Kailahun",
            )

    def test_update_profile(self):
        user = AccountService.register(
            "farm2", "farm2@example.com", "pass", "farmer",
            "+23277000011", "Farmer Two", "Northern",
        )
        FarmerService.create_profile(user.id, "Makeni", None, "Makeni")
        profile = FarmerService.update_profile(
            user.id, farm_size_hectares=3.0, community="Makeni Central"
        )
        self.assertEqual(profile.farm_size_hectares, 3.0)
        self.assertEqual(profile.community, "Makeni Central")


class FarmerAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = AccountService.register(
            "fapi", "fapi@example.com", "pass", "farmer",
            "+23277000055", "Farmer API", "Eastern",
        )
        self.refresh = RefreshToken.for_user(self.user)
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {self.refresh.access_token}"
        )

    def test_create_profile_api(self):
        resp = self.client.post("/api/farmers/profile/", {
            "farm_location": "Kailahun Village", "farm_size_hectares": 2.5,
            "community": "Kailahun",
        }, format="json")
        self.assertEqual(resp.status_code, 201, resp.content)

    def test_buyer_cannot_create_farmer_profile_api(self):
        buyer = AccountService.register(
            "bapi", "bapi@example.com", "pass", "buyer",
            "+23277000056", "Buyer API", "Western Area Urban",
        )
        refresh = RefreshToken.for_user(buyer)
        client = APIClient()
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {refresh.access_token}")
        resp = client.post("/api/farmers/profile/", {
            "farm_location": "Kailahun", "community": "Kailahun",
        }, format="json")
        self.assertEqual(resp.status_code, 403, resp.content)
