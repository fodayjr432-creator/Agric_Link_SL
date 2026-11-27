"""Transporter management service: profiles, availability, deliveries."""

from typing import Optional, List
from config import generate_id
from models.user import TransporterProfile, User
from repositories.user_repository import UserRepository
from validation.validators import require_non_empty, require_positive_number, ValidationError
from validation.business_rules import BusinessRules, BusinessRuleError


class TransporterService:
    def __init__(self, user_repo: UserRepository, rules: BusinessRules):
        self.user_repo = user_repo
        self.rules = rules

    def create_profile(
        self,
        user_id: str,
        vehicle_type: str,
        vehicle_capacity_kg: float,
        operating_locations: str = "",
    ) -> TransporterProfile:
        user = self.rules.require_active_user(user_id)
        self.rules.require_role(user, "transporter")
        vehicle_type = require_non_empty(vehicle_type, "vehicle_type")
        vehicle_capacity_kg = require_positive_number(
            vehicle_capacity_kg, "vehicle_capacity_kg"
        )
        operating_locations = require_non_empty(operating_locations, "operating_locations")

        profile = TransporterProfile(
            id=generate_id("transporterprof_"),
            user_id=user_id,
            vehicle_type=vehicle_type,
            vehicle_capacity_kg=vehicle_capacity_kg,
            operating_locations=operating_locations,
            availability_status="available",
        )
        setattr(user, "profile", profile)
        return profile

    def update_availability(self, user_id: str, status: str) -> TransporterProfile:
        user = self.rules.require_active_user(user_id)
        self.rules.require_role(user, "transporter")
        profile = getattr(user, "profile", None)
        if profile is None:
            raise BusinessRuleError("Transporter profile not found")
        if status not in ("available", "unavailable", "busy"):
            raise ValueError("status must be 'available', 'unavailable', or 'busy'")
        profile.availability_status = status
        profile.touch()
        return profile

    def get_profile(self, user_id: str) -> Optional[TransporterProfile]:
        user = self.user_repo.get(user_id)
        if user is None:
            return None
        return getattr(user, "profile", None)

    def get_available_transporters(self) -> List[User]:
        return [
            u for u in self.user_repo.get_active_by_role("transporter")
            if getattr(u, "profile", None) is not None
            and u.profile.availability_status == "available"
        ]

    def get_all_transporters(self) -> List[User]:
        return self.user_repo.get_active_by_role("transporter")
