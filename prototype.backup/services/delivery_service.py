"""Delivery and logistics management service."""

from typing import Optional, List
from config import generate_id
from models.delivery import Delivery
from repositories.delivery_repository import DeliveryRepository
from repositories.user_repository import UserRepository
from repositories.order_repository import OrderRepository
from validation.business_rules import BusinessRules, BusinessRuleError
from validation.validators import require_non_empty, require_positive_number, ValidationError


class DeliveryService:
    def __init__(
        self,
        delivery_repo: DeliveryRepository,
        user_repo: UserRepository,
        order_repo: OrderRepository,
        rules: BusinessRules,
    ):
        self.delivery_repo = delivery_repo
        self.user_repo = user_repo
        self.order_repo = order_repo
        self.rules = rules

    def create_delivery_request(
        self,
        order_id: str,
        pickup_location: str,
        destination: str,
        estimated_cost: float,
    ) -> Delivery:
        order = self.rules.validate_delivery_order(order_id)
        pickup_location = require_non_empty(pickup_location, "pickup_location")
        destination = require_non_empty(destination, "destination")
        estimated_cost = require_positive_number(estimated_cost, "estimated_cost")

        # prevent duplicate delivery for same order
        existing = self.delivery_repo.get_by_order(order_id)
        if existing:
            raise BusinessRuleError(f"A delivery already exists for order {order_id}")

        delivery = Delivery(
            id=generate_id("dlv_"),
            delivery_reference=generate_id("DLV-"),
            order_id=order_id,
            transporter_id="",
            pickup_location=pickup_location,
            destination=destination,
            status="Pending Assignment",
            estimated_cost=estimated_cost,
        )
        self.delivery_repo.add(delivery)
        return delivery

    def assign_transporter(
        self,
        delivery_id: str,
        transporter_id: str,
    ) -> Delivery:
        delivery = self.delivery_repo.get(delivery_id)
        if delivery is None:
            raise BusinessRuleError(f"Delivery {delivery_id} does not exist")
        if delivery.status != "Pending Assignment":
            raise BusinessRuleError(
                f"Cannot assign transporter to delivery in status '{delivery.status}'"
            )

        transporter = self.user_repo.get(transporter_id)
        if transporter is None:
            raise BusinessRuleError(f"Transporter {transporter_id} does not exist")
        self.rules.require_role(transporter, "transporter")
        profile = getattr(transporter, "profile", None)
        if profile is None:
            raise BusinessRuleError("Transporter profile not found")
        if profile.availability_status != "available":
            raise BusinessRuleError("Transporter is not available for assignment")

        # check vehicle capacity against order total quantity
        order = self.order_repo.get(delivery.order_id)
        total_qty = sum(item.quantity for item in order.items)
        if total_qty > profile.vehicle_capacity_kg:
            raise BusinessRuleError(
                f"Vehicle capacity {profile.vehicle_capacity_kg}kg insufficient "
                f"for order quantity {total_qty}kg"
            )

        delivery.transporter_id = transporter_id
        delivery.transition_to("Assigned")
        self.delivery_repo.update(delivery)

        # mark transporter busy
        profile.availability_status = "busy"
        profile.touch()
        return delivery

    def schedule_pickup(self, delivery_id: str) -> Delivery:
        delivery = self._get(delivery_id)
        delivery.transition_to("Pickup Scheduled")
        self.delivery_repo.update(delivery)
        return delivery

    def mark_collected(self, delivery_id: str) -> Delivery:
        delivery = self._get(delivery_id)
        delivery.transition_to("Collected")
        self.delivery_repo.update(delivery)
        return delivery

    def mark_in_transit(self, delivery_id: str) -> Delivery:
        delivery = self._get(delivery_id)
        delivery.transition_to("In Transit")
        self.delivery_repo.update(delivery)
        return delivery

    def mark_delivered(self, delivery_id: str) -> Delivery:
        delivery = self._get(delivery_id)
        delivery.transition_to("Delivered")
        self.delivery_repo.update(delivery)
        # free the transporter upon successful delivery
        if delivery.transporter_id:
            transporter = self.user_repo.get(delivery.transporter_id)
            if transporter:
                profile = getattr(transporter, "profile", None)
                if profile:
                    profile.availability_status = "available"
                    profile.touch()
        return delivery

    def mark_failed(self, delivery_id: str) -> Delivery:
        delivery = self._get(delivery_id)
        delivery.transition_to("Failed")
        self.delivery_repo.update(delivery)
        # free transporter
        if delivery.transporter_id:
            transporter = self.user_repo.get(delivery.transporter_id)
            if transporter:
                profile = getattr(transporter, "profile", None)
                if profile:
                    profile.availability_status = "available"
                    profile.touch()
        return delivery

    def cancel_delivery(self, delivery_id: str) -> Delivery:
        delivery = self._get(delivery_id)
        delivery.transition_to("Cancelled")
        self.delivery_repo.update(delivery)
        if delivery.transporter_id:
            transporter = self.user_repo.get(delivery.transporter_id)
            if transporter:
                profile = getattr(transporter, "profile", None)
                if profile:
                    profile.availability_status = "available"
                    profile.touch()
        return delivery

    def get_delivery(self, delivery_id: str) -> Optional[Delivery]:
        return self.delivery_repo.get(delivery_id)

    def get_deliveries_by_order(self, order_id: str) -> List[Delivery]:
        return self.delivery_repo.get_by_order(order_id)

    def get_deliveries_by_transporter(self, transporter_id: str) -> List[Delivery]:
        return self.delivery_repo.get_by_transporter(transporter_id)

    def get_all_deliveries(self) -> List[Delivery]:
        return self.delivery_repo.get_all()

    def get_pending_assignment(self) -> List[Delivery]:
        return self.delivery_repo.get_pending_assignment()

    def _get(self, delivery_id: str) -> Delivery:
        delivery = self.delivery_repo.get(delivery_id)
        if delivery is None:
            raise BusinessRuleError(f"Delivery {delivery_id} does not exist")
        return delivery
