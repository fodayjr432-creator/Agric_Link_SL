"""Transporter app tests."""
from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from accounts.services import AccountService
from transporters.services import TransporterService


class TransporterServiceTests(TestCase):
    def test_profile_and_availability(self):
        u = AccountService.register(
            "trans", "trans@example.com", "pass", "transporter",
            "+23277000016", "Transporter One", "Northern",
        )
        prof = TransporterService.create_profile(
            u.id, "Truck", 5000.0, "Northern, Eastern",
        )
        self.assertEqual(prof.vehicle_capacity_kg, 5000.0)
        self.assertEqual(prof.availability_status, "available")

        TransporterService.update_availability(u.id, "busy")
        prof.refresh_from_db()
        self.assertEqual(prof.availability_status, "busy")

        avail = TransporterService.get_available_transporters()
        self.assertNotIn(u, avail)

    def test_only_transporter_can_create_profile(self):
        buyer = AccountService.register(
            "b", "b@example.com", "pass", "buyer",
            "+23277000015", "Buyer", "Eastern",
        )
        with self.assertRaises(Exception):
            TransporterService.create_profile(
                buyer.id, "Truck", 1000.0, "Eastern",
            )


class TransporterAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = AccountService.register(
            "tapi", "tapi@example.com", "pass", "transporter",
            "+23277000058", "Transporter API", "Northern",
        )
        self.refresh = RefreshToken.for_user(self.user)
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {self.refresh.access_token}"
        )

    def test_create_profile_api(self):
        resp = self.client.post("/api/transporters/profile/", {
            "vehicle_type": "Truck", "vehicle_capacity_kg": 5000,
            "operating_locations": "Northern, Eastern",
        }, format="json")
        self.assertEqual(resp.status_code, 201, resp.content)

    def test_buyer_cannot_create_transporter_profile_api(self):
        buyer = AccountService.register(
            "bapi2", "bapi2@example.com", "pass", "buyer",
            "+23277000059", "Buyer API 2", "Western Area Urban",
        )
        refresh = RefreshToken.for_user(buyer)
        client = APIClient()
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {refresh.access_token}")
        resp = client.post("/api/transporters/profile/", {
            "vehicle_type": "Truck", "vehicle_capacity_kg": 1000,
        }, format="json")
        self.assertEqual(resp.status_code, 403, resp.content)
