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
from payments.services import PaymentService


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
        self.admin = AccountService.register(
            "dadmin", "dadmin@example.com", "pass", "administrator",
            "+23277000040", "Dispatch Admin", "Western Area Urban",
        )
        self.listing = ListingService.create_listing(
            self.grower.id, "Rice", "Grains", 100, "kilograms", 5000, "Rice", "Kenema",
        )
        self.order = OrderService.create_order(
            self.buyer.id, [{"listing_id": str(self.listing.id), "quantity": 50}]
        )
        OrderService.accept_order_item(
            self.order.id, self.order.items.first().id, self.grower.id
        )
        payment = PaymentService.initiate_payment(
            self.order.id, self.order.total_value, "Mobile Money", self.buyer.id
        )
        PaymentService.simulate_payment_provider(payment.id, self.buyer.id, True)

    def test_assignment_and_capacity_check(self):
        d = DeliveryService.create_delivery_request(
            self.order.id, "Kenema", "Freetown", 200.0, self.buyer.id,
        )
        self.assertEqual(d.status, "Pending Assignment")

        DeliveryService.assign_transporter(d.id, self.trans.id, self.admin.id)
        d.refresh_from_db()
        self.assertEqual(d.status, "Assigned")
        self.assertEqual(str(d.transporter_id), str(self.trans.transporter_profile.id))
        self.trans.transporter_profile.refresh_from_db()
        self.assertEqual(self.trans.transporter_profile.availability_status, "busy")

        with self.assertRaises(Exception):
            DeliveryService.assign_transporter(d.id, self.trans.id, self.buyer.id)

        # capacity exceeded
        listing2 = ListingService.create_listing(
            self.grower.id, "Cassava", "Tubers", 200, "kilograms", 2000, "Cassava", "Kenema",
        )
        o2 = OrderService.create_order(
            self.buyer.id, [{"listing_id": str(listing2.id), "quantity": 150}]
        )
        OrderService.accept_order_item(o2.id, o2.items.first().id, self.grower.id)
        payment2 = PaymentService.initiate_payment(
            o2.id, o2.total_value, "Mobile Money", self.buyer.id
        )
        PaymentService.simulate_payment_provider(payment2.id, self.buyer.id, True)
        profile = self.trans.transporter_profile
        profile.availability_status = "available"
        profile.save(update_fields=["availability_status", "updated_at"])
        d2 = DeliveryService.create_delivery_request(
            o2.id, "Kenema", "Freetown", 200.0, self.buyer.id
        )
        from core.exceptions import BusinessRuleError
        with self.assertRaises(BusinessRuleError):
            DeliveryService.assign_transporter(d2.id, self.trans.id, self.admin.id)

    def test_status_transitions(self):
        d = DeliveryService.create_delivery_request(
            self.order.id, "Kenema", "Freetown", 200.0, self.buyer.id,
        )
        DeliveryService.assign_transporter(d.id, self.trans.id, self.admin.id)
        DeliveryService.schedule_pickup(d.id, self.trans.id)
        DeliveryService.mark_collected(d.id, self.trans.id)
        DeliveryService.mark_in_transit(d.id, self.trans.id)
        DeliveryService.mark_delivered(d.id, self.trans.id)
        d.refresh_from_db()
        self.assertEqual(d.status, "Delivered")
        self.assertIsNotNone(d.confirmed_at)
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, "Delivered")
        self.assertIsNone(d.buyer_confirmed_at)
        confirmed = DeliveryService.confirm_delivery(d.id, self.buyer.id)
        self.assertIsNotNone(confirmed.buyer_confirmed_at)
        # transporter freed
        self.trans.transporter_profile.refresh_from_db()
        self.assertEqual(self.trans.transporter_profile.availability_status, "available")

    def test_service_rejects_delivery_update_by_non_assigned_transporter(self):
        d = DeliveryService.create_delivery_request(
            self.order.id, "Kenema", "Freetown", 200.0, self.buyer.id
        )
        DeliveryService.assign_transporter(d.id, self.trans.id, self.admin.id)
        other = AccountService.register(
            "othertrans", "othertrans@example.com", "pass", "transporter",
            "+23277000041", "Other Transporter", "Northern",
        )
        TransporterService.create_profile(other.id, "Truck", 100.0, "Northern")
        with self.assertRaises(Exception):
            DeliveryService.mark_delivered(d.id, other.id)

    def test_delivery_request_requires_paid_order(self):
        unpaid = OrderService.create_order(
            self.buyer.id, [{"listing_id": str(self.listing.id), "quantity": 1}]
        )
        with self.assertRaises(Exception):
            DeliveryService.create_delivery_request(
                unpaid.id, "Kenema", "Bo", 20, self.buyer.id
            )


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
        OrderService.accept_order_item(
            self.order.id, self.order.items.first().id, self.grower.id
        )
        payment = PaymentService.initiate_payment(
            self.order.id, self.order.total_value, "Mobile Money", self.buyer.id
        )
        PaymentService.simulate_payment_provider(payment.id, self.buyer.id, True)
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
        self.assertEqual(resp.status_code, 403, resp.content)

        admin = AccountService.register(
            "dispatchadmin", "dispatchadmin@example.com", "pass", "administrator",
            "+23277000088", "Dispatch Admin", "Western Area Urban",
        )
        admin_token = RefreshToken.for_user(admin)
        admin_client = APIClient()
        admin_client.credentials(HTTP_AUTHORIZATION=f"Bearer {admin_token.access_token}")
        resp = admin_client.post(f"/api/deliveries/{delivery_id}/assign/", {
            "transporter_id": str(self.trans.id),
        }, format="json")
        self.assertEqual(resp.status_code, 200, resp.content)
        self.assertEqual(resp.data["status"], "Assigned")

    def test_buyer_cannot_request_delivery_for_another_buyer_order(self):
        other = AccountService.register(
            "otherdelivery", "otherdelivery@example.com", "pass", "buyer",
            "+23277000089", "Other Buyer", "Northern",
        )
        other_order = OrderService.create_order(
            other.id, [{"listing_id": str(self.listing.id), "quantity": 1}]
        )
        client = APIClient()
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.buyer_refresh.access_token}")
        response = client.post("/api/deliveries/", {
            "order_id": str(other_order.id), "pickup_location": "Kenema",
            "destination": "Bo", "estimated_cost": 20,
        }, format="json")
        self.assertEqual(response.status_code, 404, response.content)

    def test_only_order_buyer_can_confirm_delivery(self):
        delivery = DeliveryService.create_delivery_request(
            self.order.id, "Kenema", "Freetown", 20, self.buyer.id
        )
        admin = AccountService.register(
            "confirmadmin", "confirmadmin@example.com", "pass", "administrator",
            "+23277000090", "Dispatch Admin", "Western Area Urban",
        )
        DeliveryService.assign_transporter(delivery.id, self.trans.id, admin.id)
        DeliveryService.schedule_pickup(delivery.id, self.trans.id)
        DeliveryService.mark_collected(delivery.id, self.trans.id)
        DeliveryService.mark_in_transit(delivery.id, self.trans.id)
        DeliveryService.mark_delivered(delivery.id, self.trans.id)

        other = AccountService.register(
            "confirmother", "confirmother@example.com", "pass", "buyer",
            "+23277000091", "Other Buyer", "Southern",
        )
        token = RefreshToken.for_user(other)
        client = APIClient()
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {token.access_token}")
        response = client.post(f"/api/deliveries/{delivery.id}/confirm/")
        self.assertEqual(response.status_code, 404, response.content)

    def test_transporter_cannot_update_unassigned_delivery(self):
        delivery = DeliveryService.create_delivery_request(
            self.order.id, "Kenema", "Bo", 20, self.buyer.id
        )
        client = APIClient()
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.trans_refresh.access_token}")
        response = client.post(f"/api/deliveries/{delivery.id}/pickup/")
        self.assertEqual(response.status_code, 404, response.content)
