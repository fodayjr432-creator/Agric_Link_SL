"""Transporter management business service."""
from django.db import transaction

from core.exceptions import BusinessRuleError
from core.validators import require_non_empty, require_positive_number
from .models import TransporterProfile
from accounts.models import User
from accounts.services import AccountService


class TransporterService:
    @staticmethod
    def _require_transporter_user(user_id, require_profile=True):
        user = AccountService.get_user(user_id)
        if user is None:
            raise BusinessRuleError(f"User with id {user_id} does not exist")
        if not user.is_active:
            raise BusinessRuleError(f"User {user.username} is deactivated")
        if not user.is_transporter():
            raise BusinessRuleError(
                f"User {user.username} ({user.role}) is not authorised for transporter operation"
            )
        if require_profile:
            profile = getattr(user, "transporter_profile", None)
            if profile is None:
                raise BusinessRuleError("Transporter profile not found")
            return user, profile
        return user, None

    @staticmethod
    @transaction.atomic
    def create_profile(user_id, vehicle_type, vehicle_capacity_kg, operating_locations=""):
        user, _ = TransporterService._require_transporter_user(user_id, require_profile=False)
        vehicle_type = require_non_empty(vehicle_type, "vehicle_type")
        vehicle_capacity_kg = require_positive_number(
            vehicle_capacity_kg, "vehicle_capacity_kg"
        )
        operating_locations = require_non_empty(operating_locations, "operating_locations")
        profile, _ = TransporterProfile.objects.update_or_create(
            user=user,
            defaults={
                "vehicle_type": vehicle_type,
                "vehicle_capacity_kg": vehicle_capacity_kg,
                "operating_locations": operating_locations,
                "availability_status": "available",
            },
        )
        return profile

    @staticmethod
    @transaction.atomic
    def update_availability(user_id, status):
        user, profile = TransporterService._require_transporter_user(user_id)
        if status not in ("available", "unavailable", "busy"):
            raise ValueError(
                "status must be 'available', 'unavailable', or 'busy'"
            )
        profile.availability_status = status
        profile.save()
        return profile

    @staticmethod
    def get_profile(user_id):
        user = AccountService.get_user(user_id)
        if user is None:
            return None
        return getattr(user, "transporter_profile", None)

    @staticmethod
    def get_available_transporters():
        return User.objects.filter(
            role_ref__role_code="TRANSPORTER",
            is_active=True,
            transporter_profile__availability_status="available",
        )

    @staticmethod
    def get_all_transporters():
        return User.objects.filter(role_ref__role_code="TRANSPORTER", is_active=True)
