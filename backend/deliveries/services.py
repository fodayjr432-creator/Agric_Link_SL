"""Delivery and logistics business service.

The live schema links a delivery to an ``order_fulfilment`` (per farmer), not to
the order header. A buyer delivery request therefore creates one delivery per
fulfilment of the order. ``buyer_confirmed_at`` is not mapped yet (Phase 8.3d),
so buyer confirmation is validated but not persisted.
"""
import uuid
from decimal import Decimal

from django.db import transaction

from core.exceptions import BusinessRuleError
from core.audit import record_activity
from core.validators import require_non_empty, require_positive_number
from .models import Delivery
from orders.models import Order
from payments.models import Payment
from accounts.services import AccountService
from transporters.models import TransporterProfile


class DeliveryService:
    @staticmethod
    @transaction.atomic
    def create_delivery_request(order_id, pickup_location, destination, estimated_cost, buyer_id):
        try:
            order = Order.objects.select_for_update().select_related("buyer__user").get(pk=order_id)
        except Order.DoesNotExist:
            raise BusinessRuleError(f"Order {order_id} does not exist")
        buyer = AccountService.get_user(buyer_id)
        if buyer is None or not buyer.is_active or not buyer.is_buyer():
            raise BusinessRuleError("Only an active buyer can request delivery")
        if order.buyer.user_id != buyer.id:
            raise BusinessRuleError("Buyer is not authorised to request this delivery")
        if order.status in ("Cancelled", "Rejected", "Disputed"):
            raise BusinessRuleError(f"Cannot request delivery for order in status '{order.status}'")
        if order.status != "Paid" or not Payment.objects.filter(
            order=order, status__in=("Successful", "Held")
        ).exists():
            raise BusinessRuleError("Delivery can only be requested for a paid order")
        pickup_location = require_non_empty(pickup_location, "pickup_location")
        destination = require_non_empty(destination, "destination")
        estimated_cost = require_positive_number(estimated_cost, "estimated_cost")

        fulfilments = list(order.fulfilments.all())
        if not fulfilments:
            raise BusinessRuleError(f"Order {order_id} has no fulfilments to deliver")
        if Delivery.objects.filter(fulfilment__order=order).exists():
            raise BusinessRuleError(f"A delivery already exists for order {order_id}")

        deliveries = []
        for fulfilment in fulfilments:
            delivery = Delivery.objects.create(
                delivery_reference="DLV-" + uuid.uuid4().hex[:12],
                fulfilment=fulfilment,
                transporter=None,
                pickup_location=pickup_location,
                destination=destination,
                status="Pending Assignment",
                estimated_cost=estimated_cost,
            )
            deliveries.append(delivery)
        order.transition_to("Processing")
        record_activity(buyer.id, "delivery_requested", "delivery", deliveries[0].id)
        return deliveries

    @staticmethod
    @transaction.atomic
    def assign_transporter(delivery_id, transporter_id, dispatcher_id):
        dispatcher = AccountService.get_user(dispatcher_id)
        if dispatcher is None or not dispatcher.is_active or not dispatcher.is_admin():
            raise BusinessRuleError("Only an active administrator can assign transporters")
        try:
            delivery = Delivery.objects.select_for_update().get(pk=delivery_id)
        except Delivery.DoesNotExist:
            raise BusinessRuleError(f"Delivery {delivery_id} does not exist")
        if delivery.status != "Pending Assignment":
            raise BusinessRuleError(
                f"Cannot assign transporter to delivery in status '{delivery.status}'"
            )
        try:
            profile = TransporterProfile.objects.select_for_update().select_related("user").get(
                user_id=transporter_id
            )
        except TransporterProfile.DoesNotExist:
            raise BusinessRuleError(f"Transporter {transporter_id} does not exist")
        if not profile.user.is_active:
            raise BusinessRuleError("Transporter account is deactivated")
        if profile.availability_status != "available":
            raise BusinessRuleError("Transporter is not available for assignment")

        order = Order.objects.select_for_update().get(pk=delivery.fulfilment.order_id)
        if order.status != "Processing":
            raise BusinessRuleError(
                f"Cannot assign transporter while order is '{order.status}'"
            )
        total_qty = Decimal("0")
        for item in delivery.fulfilment.items.select_related("listing"):
            if item.listing.unit == "kilograms":
                total_qty += item.quantity
            elif item.listing.unit == "tonnes":
                total_qty += item.quantity * Decimal("1000")
            else:
                raise BusinessRuleError(
                    f"Cannot verify vehicle capacity for listing unit '{item.listing.unit}'"
                )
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
        record_activity(dispatcher.id, "transporter_assigned", "delivery", delivery.id)
        return delivery

    @staticmethod
    @transaction.atomic
    def _transition(delivery_id, new_status, actor_id, free_transporter=False):
        actor = AccountService.get_user(actor_id)
        if actor is None or not actor.is_active or not actor.is_transporter():
            raise BusinessRuleError("Only an active transporter can update delivery status")
        try:
            delivery = (
                Delivery.objects.select_for_update(of=("self",))
                .select_related("transporter__user")
                .get(pk=delivery_id)
            )
        except Delivery.DoesNotExist:
            raise BusinessRuleError(f"Delivery {delivery_id} does not exist")
        if delivery.transporter_id is None or delivery.transporter.user_id != actor.id:
            raise BusinessRuleError("Transporter is not assigned to this delivery")
        try:
            delivery.transition_to(new_status)
        except ValueError as exc:
            raise BusinessRuleError(str(exc)) from exc
        order_steps = {
            "Pickup Scheduled": ("Processing", "Ready for Collection"),
            "In Transit": ("Ready for Collection", "In Transit"),
            "Delivered": ("In Transit", "Delivered"),
        }
        if new_status in order_steps:
            expected, target = order_steps[new_status]
            order = Order.objects.select_for_update().get(pk=delivery.fulfilment.order_id)
            if order.status != expected:
                raise BusinessRuleError(
                    f"Cannot mark delivery {new_status.lower()} while order is '{order.status}'"
                )
            order.transition_to(target)
        if free_transporter and delivery.transporter_id:
            profile = delivery.transporter
            profile.availability_status = "available"
            profile.save(update_fields=["availability_status", "updated_at"])
        record_activity(
            actor.id,
            f"delivery_{new_status.lower().replace(' ', '_')}",
            "delivery",
            delivery.id,
        )
        return delivery

    @staticmethod
    def schedule_pickup(delivery_id, actor_id):
        return DeliveryService._transition(delivery_id, "Pickup Scheduled", actor_id)

    @staticmethod
    def mark_collected(delivery_id, actor_id):
        return DeliveryService._transition(delivery_id, "Collected", actor_id)

    @staticmethod
    def mark_in_transit(delivery_id, actor_id):
        return DeliveryService._transition(delivery_id, "In Transit", actor_id)

    @staticmethod
    def mark_delivered(delivery_id, actor_id):
        return DeliveryService._transition(delivery_id, "Delivered", actor_id, free_transporter=True)

    @staticmethod
    @transaction.atomic
    def confirm_delivery(delivery_id, buyer_id):
        buyer = AccountService.get_user(buyer_id)
        if buyer is None or not buyer.is_active or not buyer.is_buyer():
            raise BusinessRuleError("Only an active buyer can confirm delivery")
        try:
            delivery = (
                Delivery.objects.select_for_update(of=("self",))
                .select_related("fulfilment__order__buyer__user")
                .get(pk=delivery_id)
            )
        except Delivery.DoesNotExist:
            raise BusinessRuleError(f"Delivery {delivery_id} does not exist")
        if delivery.fulfilment.order.buyer.user_id != buyer.id:
            raise BusinessRuleError("Buyer is not authorised to confirm this delivery")
        if delivery.status != "Delivered":
            raise BusinessRuleError("Only a delivered order can be confirmed")
        # ``buyer_confirmed_at`` is not mapped yet (Phase 8.3d); confirmation is
        # validated and audited but not persisted to the database.
        record_activity(buyer.id, "delivery_confirmed_by_buyer", "delivery", delivery.id)
        return delivery

    @staticmethod
    def mark_failed(delivery_id, actor_id):
        return DeliveryService._transition(delivery_id, "Failed", actor_id, free_transporter=True)

    @staticmethod
    def cancel_delivery(delivery_id, actor_id):
        return DeliveryService._transition(delivery_id, "Cancelled", actor_id, free_transporter=True)

    @staticmethod
    def get_delivery(delivery_id):
        try:
            return Delivery.objects.get(pk=delivery_id)
        except Delivery.DoesNotExist:
            return None

    @staticmethod
    def get_deliveries_by_order(order_id):
        return Delivery.objects.filter(fulfilment__order_id=order_id).order_by("-created_at")

    @staticmethod
    def get_deliveries_by_transporter(transporter_id):
        return Delivery.objects.filter(transporter__user_id=transporter_id).order_by("-created_at")

    @staticmethod
    def get_all_deliveries():
        return Delivery.objects.all().order_by("-created_at")

    @staticmethod
    def get_pending_assignment():
        return Delivery.objects.filter(status="Pending Assignment").order_by("-created_at")