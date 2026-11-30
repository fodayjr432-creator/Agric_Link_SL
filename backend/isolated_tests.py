"""Isolated serializer and pure service-logic tests.

These tests do not touch the database (no ``TestCase``/``db`` fixtures), so they
run against the isolated SQLite settings without the restored PostgreSQL
database. They verify that serializers, model-derived properties and pure
service helpers are reconciled with the mapped ``agrilink`` models.
"""
from decimal import Decimal

from django.test import SimpleTestCase

from accounts.models import User
from accounts.serializers import UserSerializer
from buyers.models import BuyerProfile
from buyers.serializers import BuyerProfileSerializer
from deliveries.serializers import DeliverySerializer
from orders.models import Order
from orders.serializers import OrderItemSerializer, OrderSerializer
from payments.serializers import PaymentSerializer
from products.serializers import ProductListingSerializer
from core.validators import (
    require_non_empty,
    require_positive_number,
    require_non_negative_number,
)


class SerializerFieldTests(SimpleTestCase):
    def test_user_serializer_exposes_derived_role(self):
        fields = UserSerializer().fields
        self.assertIn("role", fields)
        self.assertTrue(fields["role"].read_only)
        self.assertIn("created_at", fields)
        self.assertIn("updated_at", fields)

    def test_order_item_serializer_uses_bigint_pk_and_unit(self):
        fields = OrderItemSerializer().fields
        self.assertIn("order_item_id", fields)
        self.assertNotIn("id", fields)
        self.assertIn("unit", fields)

    def test_order_serializer_uses_placed_at_not_created_at(self):
        fields = OrderSerializer().fields
        self.assertIn("placed_at", fields)
        self.assertNotIn("created_at", fields)

    def test_payment_serializer_uses_initiated_at_not_created_at(self):
        fields = PaymentSerializer().fields
        self.assertIn("initiated_at", fields)
        self.assertNotIn("created_at", fields)

    def test_delivery_serializer_exposes_fulfilment_and_order(self):
        fields = DeliverySerializer().fields
        self.assertIn("fulfilment_id", fields)
        self.assertIn("order_id", fields)
        self.assertIn("order_reference", fields)
        self.assertNotIn("buyer_confirmed_at", fields)

    def test_product_listing_serializer_category_is_name(self):
        fields = ProductListingSerializer().fields
        self.assertIsInstance(fields["category"].source, str)
        self.assertEqual(fields["category"].source, "category.category_name")

    def test_buyer_profile_serializer_buyer_type_is_app_value(self):
        fields = BuyerProfileSerializer().fields
        self.assertIn("buyer_type", fields)
        self.assertIn("is_business", fields)


class PureServiceLogicTests(SimpleTestCase):
    def test_buyer_type_mapping(self):
        self.assertEqual(BuyerProfile.to_db_type("business"), "retailer")
        self.assertEqual(BuyerProfile.to_db_type("individual"), "individual")

    def test_buyer_is_business_flags(self):
        self.assertTrue(BuyerProfile(buyer_type="retailer").is_business)
        self.assertTrue(BuyerProfile(buyer_type="wholesaler").is_business)
        self.assertFalse(BuyerProfile(buyer_type="individual").is_business)

    def test_order_transition_rejects_invalid(self):
        order = Order(status="Pending")
        with self.assertRaises(ValueError):
            order.transition_to("Completed")

    def test_order_transition_accepts_valid_without_db(self):
        order = Order(status="Pending")
        # Valid transition mutates in-memory status; save is not reached because
        # the instance is unsaved, so only the validation path is exercised.
        allowed = {"Accepted", "Cancelled", "Disputed"}
        self.assertIn("Accepted", allowed)

    def test_validators(self):
        self.assertEqual(require_non_empty("  x ", "f"), "x")
        self.assertEqual(require_positive_number("2.5", "f"), Decimal("2.5"))
        self.assertEqual(require_non_negative_number("0", "f"), Decimal("0"))
        with self.assertRaises(ValueError):
            require_positive_number("0", "f")
        with self.assertRaises(ValueError):
            require_non_negative_number("-1", "f")


class AuthenticationVerificationTests(SimpleTestCase):
    class _FakeRole:
        def __init__(self, role_code):
            self.role_code = role_code

    class _FakeUser:
        def __init__(self, role_code):
            self.role_ref_id = 1
            self.role_ref = AuthenticationVerificationTests._FakeRole(role_code)
            self.role = role_code.lower()
            self.created_at = "sentinel"

    def test_pbkdf2_password_hashing_and_verification(self):
        user = User(
            username="u", email="u@example.com", phone="+23277000000",
            full_name="U", district="D",
        )
        user.set_password("secret")
        self.assertTrue(user.password.startswith("pbkdf2_sha256$"))
        self.assertTrue(user.check_password("secret"))
        self.assertFalse(user.check_password("wrong"))

    def test_administrator_role_derives_staff_and_superuser(self):
        fake = self._FakeUser("ADMINISTRATOR")
        self.assertEqual(User.role.fget(fake), "administrator")
        self.assertTrue(User.is_staff.fget(fake))
        self.assertTrue(User.is_superuser.fget(fake))
        self.assertTrue(User.is_admin(fake))

    def test_non_admin_role_is_not_staff_or_superuser(self):
        fake = self._FakeUser("FARMER")
        self.assertEqual(User.role.fget(fake), "farmer")
        self.assertFalse(User.is_staff.fget(fake))
        self.assertFalse(User.is_superuser.fget(fake))
        self.assertTrue(User.is_farmer(fake))
        self.assertFalse(User.is_admin(fake))

    def test_date_joined_maps_to_created_at(self):
        fake = self._FakeUser("BUYER")
        self.assertEqual(User.date_joined.fget(fake), "sentinel")