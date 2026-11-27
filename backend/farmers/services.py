"""Farmer management business service (profiles only).

Listing ownership lives in the products app; this service owns farmer
profiles and the rule that only farmers may perform farmer operations.
"""
from django.db import transaction

from core.exceptions import BusinessRuleError
from core.validators import require_non_empty, require_positive_number
from .models import FarmerProfile
from accounts.models import User
from accounts.services import AccountService


class FarmerService:
    @staticmethod
    def _require_farmer_user(user_id, require_profile=True):
        user = AccountService.get_user(user_id)
        if user is None:
            raise BusinessRuleError(f"User with id {user_id} does not exist")
        if not user.is_active:
            raise BusinessRuleError(f"User {user.username} is deactivated")
        if not user.is_farmer():
            raise BusinessRuleError(
                f"User {user.username} ({user.role}) is not authorised for farmer operation"
            )
        if require_profile:
            profile = getattr(user, "farmer_profile", None)
            if profile is None:
                raise BusinessRuleError("Farmer profile not found")
            return user, profile
        return user, None

    @staticmethod
    @transaction.atomic
    def create_profile(user_id, farm_location, farm_size_hectares=None, community=None):
        user, _ = FarmerService._require_farmer_user(user_id, require_profile=False)
        farm_location = require_non_empty(farm_location, "farm_location")
        profile, _ = FarmerProfile.objects.update_or_create(
            user=user,
            defaults={
                "farm_location": farm_location,
                "farm_size_hectares": farm_size_hectares,
                "community": community or "",
            },
        )
        return profile

    @staticmethod
    @transaction.atomic
    def update_profile(user_id, farm_location=None, farm_size_hectares=None, community=None):
        user, profile = FarmerService._require_farmer_user(user_id)
        if farm_location is not None:
            profile.farm_location = require_non_empty(farm_location, "farm_location")
        if farm_size_hectares is not None:
            profile.farm_size_hectares = require_positive_number(
                farm_size_hectares, "farm_size_hectares"
            )
        if community is not None:
            profile.community = require_non_empty(community, "community")
        profile.save()
        return profile

    @staticmethod
    def get_profile(user_id):
        user = AccountService.get_user(user_id)
        if user is None:
            return None
        return getattr(user, "farmer_profile", None)
