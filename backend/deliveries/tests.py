"""Deliveries app tests."""
from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from accounts.services import AccountService
from farmers.services import FarmerService
from products.services import ListingService
from orders.services import OrderService
from transporters.services import TransporterService
from deliveries.services import DeliveryService


class DeliveryServiceTests(TestCase):
    def setUp(self):
        self.buyer = AccountService.register(
            "bdel", "bdel@example.com", "pass", "buyer",
            "+23277000037", "BuyerDel", "Western Area Urban",
        )
        self.grower = AccountService.register(
            "fdel", "fdel@example.com", "pass", "farmer",
            "+23277000038", "GrowerDel", "Eastern",
        )
        FarmerService.create_profile(self.grower.id, "Kenema", None, "Kenema")
        self.trans = AccountService.register(
            "tdel", "tdel@example.com", "pass", "transporter",
            "+23277000039", "TransDel", "Northern",
        )
        TransporterService.create_profile(
            self.trans.id, "Truck", 100.0, "Eastern",
        )
        self.listing = ListingService.create_listing(
            self.grower.id, "Rice", "Grains", 100, "kilograms", 5000, "Rice", "Kenema",
        )
        self.order = OrderService.create_order(
            self.buyer.id, [{"listing_id": str(self.listing.id), "quantity": 50}]
        )

    def test_assignment_and_capacity_check(self):
        d = DeliveryService.create_delivery_request(
            self.order.id, "Kenema", "Freetown", 200.0,
        )
        self.assertEqual(d.status, "Pending Assignment")

        DeliveryService.assign_transporter(d.id, self.trans.id)
        d.refresh_from_db()
        self.assertEqual(d.status, "Assigned")
        self.assertEqual(str(d.transporter_id), str(self.trans.transporter_profile.id))
        self.trans.transporter_profile.refresh_from_db()
        self.assertEqual(self.trans.transporter_profile.availability_status, "busy")

        # capacity exceeded
        listing2 = ListingService.create_listing(
            self.grower.id, "Cassava", "Tubers", 200, "kilograms", 2000, "Cassava", "Kenema",
        )
        o2 = OrderService.create_order(
            self.buyer.id, [{"listing_id": str(listing2.id), "quantity": 150}]
        )
        d2 = DeliveryService.create_delivery_request(o2.id, "Kenema", "Freetown", 200.0)
        from core.exceptions import BusinessRuleError
        with self.assertRaises(BusinessRuleError):
            DeliveryService.assign_transporter(d2.id, self.trans.id)

    def test_status_transitions(self):
        d = DeliveryService.create_delivery_request(
            self.order.id, "Kenema", "Freetown", 200.0,
        )
        DeliveryService.assign_transporter(d.id, self.trans.id)
        DeliveryService.schedule_pickup(d.id)
        DeliveryService.mark_collected(d.id)
        DeliveryService.mark_in_transit(d.id)
        DeliveryService.mark_delivered(d.id)
        d.refresh_from_db()
        self.assertEqual(d.status, "Delivered")
        self.assertIsNotNone(d.confirmed_at)
        # transporter freed
        self.trans.transporter_profile.refresh_from_db()
        self.assertEqual(self.trans.transporter_profile.availability_status, "available")


class DeliveryAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.buyer = AccountService.register(
            "bapi3", "bapi3@example.com", "pass", "buyer",
            "+23277000085", "Buyer API 3", "Western Area Urban",
        )
        self.grower = AccountService.register(
            "fapi3", "fapi3@example.com", "pass", "farmer",
            "+23277000086", "Grower API 3", "Eastern",
        )
        FarmerService.create_profile(self.grower.id, "Kenema", None, "Kenema")
        self.trans = AccountService.register(
            "tapi3", "tapi3@example.com", "pass", "transporter",
            "+23277000087", "Transporter API 3", "Northern",
        )
        TransporterService.create_profile(self.trans.id, "Truck", 100.0, "Eastern")
        self.listing = ListingService.create_listing(
            self.grower.id, "Rice", "Grains", 100, "kilograms", 5000, "Rice", "Kenema",
        )
        order_service = OrderService()
        self.order = order_service.create_order(
            self.buyer.id, [{"listing_id": str(self.listing.id), "quantity": 50}]
        )
        self.buyer_refresh = RefreshToken.for_user(self.buyer)
        self.trans_refresh = RefreshToken.for_user(self.trans)

    def test_create_and_assign_api(self):
        client = APIClient()
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.buyer_refresh.access_token}")
        resp = client.post("/api/deliveries/", {
            "order_id": str(self.order.id),
            "pickup_location": "Kenema",
            "destination": "Freetown",
            "estimated_cost": 200,
        }, format="json")
        self.assertEqual(resp.status_code, 201, resp.content)
        delivery_id = resp.data["id"]

        tclient = APIClient()
        tclient.credentials(HTTP_AUTHORIZATION=f"Bearer {self.trans_refresh.access_token}")
        resp = tclient.post(f"/api/deliveries/{delivery_id}/assign/", {
            "transporter_id": str(self.trans.id),
        }, format="json")
        self.assertEqual(resp.status_code, 200, resp.content)
        self.assertEqual(resp.data["status"], "Assigned")
