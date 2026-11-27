"""Delivery and logistics business service."""
from django.db import transaction
from django.utils import timezone

from core.exceptions import BusinessRuleError
from core.validators import require_non_empty, require_positive_number
from .models import Delivery
from orders.models import Order
from accounts.services import AccountService


class DeliveryService:
    @staticmethod
    @transaction.atomic
    def create_delivery_request(order_id, pickup_location, destination, estimated_cost):
        try:
            order = Order.objects.get(pk=order_id)
        except Order.DoesNotExist:
            raise BusinessRuleError(f"Order {order_id} does not exist")
        pickup_location = require_non_empty(pickup_location, "pickup_location")
        destination = require_non_empty(destination, "destination")
        estimated_cost = require_positive_number(estimated_cost, "estimated_cost")

        if Delivery.objects.filter(order=order).exists():
            raise BusinessRuleError(f"A delivery already exists for order {order_id}")

        delivery = Delivery.objects.create(
            delivery_reference="DLV-" + __import__("uuid").uuid4().hex[:12],
            order=order,
            transporter=None,
            pickup_location=pickup_location,
            destination=destination,
            status="Pending Assignment",
            estimated_cost=estimated_cost,
        )
        return delivery

    @staticmethod
    @transaction.atomic
    def assign_transporter(delivery_id, transporter_id):
        try:
            delivery = Delivery.objects.get(pk=delivery_id)
        except Delivery.DoesNotExist:
            raise BusinessRuleError(f"Delivery {delivery_id} does not exist")
        if delivery.status != "Pending Assignment":
            raise BusinessRuleError(
                f"Cannot assign transporter to delivery in status '{delivery.status}'"
            )
        from accounts.models import User
        transporter = AccountService.get_user(transporter_id)
        if transporter is None:
            raise BusinessRuleError(f"Transporter {transporter_id} does not exist")
        if not transporter.is_transporter():
            raise BusinessRuleError(
                f"User {transporter.username} ({transporter.role}) is not a transporter"
            )
        profile = getattr(transporter, "transporter_profile", None)
        if profile is None:
            raise BusinessRuleError("Transporter profile not found")
        if profile.availability_status != "available":
            raise BusinessRuleError("Transporter is not available for assignment")

        order = Order.objects.get(pk=delivery.order_id)
        total_qty = sum((item.quantity for item in order.items.all()), __import__("decimal").Decimal("0"))
        if total_qty > profile.vehicle_capacity_kg:
            raise BusinessRuleError(
                f"Vehicle capacity {profile.vehicle_capacity_kg}kg insufficient "
                f"for order quantity {total_qty}kg"
            )

        delivery.transporter = profile
        delivery.transition_to("Assigned")
        delivery.save(update_fields=["transporter", "status", "updated_at"])

        profile.availability_status = "busy"
        profile.save(update_fields=["availability_status", "updated_at"])
        return delivery

    @staticmethod
    @transaction.atomic
    def _transition(delivery_id, new_status, free_transporter=False):
        try:
            delivery = Delivery.objects.get(pk=delivery_id)
        except Delivery.DoesNotExist:
            raise BusinessRuleError(f"Delivery {delivery_id} does not exist")
        delivery.transition_to(new_status)
        delivery.save(update_fields=["status", "confirmed_at", "updated_at"])
        if free_transporter and delivery.transporter_id:
            from accounts.models import User
            transporter = AccountService.get_user(str(delivery.transporter.user_id))
            if transporter:
                profile = getattr(transporter, "transporter_profile", None)
                if profile:
                    profile.availability_status = "available"
                    profile.save(update_fields=["availability_status", "updated_at"])
        return delivery

    @staticmethod
    def schedule_pickup(delivery_id):
        return DeliveryService._transition(delivery_id, "Pickup Scheduled")

    @staticmethod
    def mark_collected(delivery_id):
        return DeliveryService._transition(delivery_id, "Collected")

    @staticmethod
    def mark_in_transit(delivery_id):
        return DeliveryService._transition(delivery_id, "In Transit")

    @staticmethod
    def mark_delivered(delivery_id):
        return DeliveryService._transition(delivery_id, "Delivered", free_transporter=True)

    @staticmethod
    def mark_failed(delivery_id):
        return DeliveryService._transition(delivery_id, "Failed", free_transporter=True)

    @staticmethod
    def cancel_delivery(delivery_id):
        return DeliveryService._transition(delivery_id, "Cancelled", free_transporter=True)

    @staticmethod
    def get_delivery(delivery_id):
        try:
            return Delivery.objects.get(pk=delivery_id)
        except Delivery.DoesNotExist:
            return None

    @staticmethod
    def get_deliveries_by_order(order_id):
        return Delivery.objects.filter(order_id=order_id).order_by("-created_at")

    @staticmethod
    def get_deliveries_by_transporter(transporter_id):
        return Delivery.objects.filter(transporter__user_id=transporter_id).order_by("-created_at")

    @staticmethod
    def get_all_deliveries():
        return Delivery.objects.all().order_by("-created_at")

    @staticmethod
    def get_pending_assignment():
        return Delivery.objects.filter(status="Pending Assignment").order_by("-created_at")
