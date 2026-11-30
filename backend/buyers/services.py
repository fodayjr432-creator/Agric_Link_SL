"""Buyer management business service.

``buyer_type`` is accepted at the application layer as ``individual``/
``business`` and mapped to the stored DB value (``business`` -> ``retailer``)
via ``BuyerProfile.to_db_type``; the DB CHECK constraint is never changed.
"""
from django.db import transaction

from core.exceptions import BusinessRuleError
from core.validators import require_non_empty
from .models import BuyerProfile
from orders.models import Order
from accounts.models import User
from accounts.services import AccountService

APP_BUYER_TYPES = ("individual", "business")


class BuyerService:
    @staticmethod
    def _require_buyer_user(user_id, require_profile=True):
        user = AccountService.get_user(user_id)
        if user is None:
            raise BusinessRuleError(f"User with id {user_id} does not exist")
        if not user.is_active:
            raise BusinessRuleError(f"User {user.username} is deactivated")
        if not user.is_buyer():
            raise BusinessRuleError(
                f"User {user.username} ({user.role}) is not authorised for buyer operation"
            )
        if require_profile:
            profile = getattr(user, "buyer_profile", None)
            if profile is None:
                raise BusinessRuleError("Buyer profile not found")
            return user, profile
        return user, None

    @staticmethod
    @transaction.atomic
    def create_profile(user_id, buyer_type="individual", business_name=None):
        user, _ = BuyerService._require_buyer_user(user_id, require_profile=False)
        buyer_type = require_non_empty(buyer_type, "buyer_type")
        if buyer_type not in APP_BUYER_TYPES:
            raise BusinessRuleError("buyer_type must be 'individual' or 'business'")
        profile, _ = BuyerProfile.objects.update_or_create(
            user=user,
            defaults={
                "buyer_type": BuyerProfile.to_db_type(buyer_type),
                "business_name": business_name or None,
            },
        )
        return profile

    @staticmethod
    @transaction.atomic
    def update_profile(user_id, buyer_type=None, business_name=None):
        user, profile = BuyerService._require_buyer_user(user_id)
        if buyer_type is not None:
            if buyer_type not in APP_BUYER_TYPES:
                raise BusinessRuleError("buyer_type must be 'individual' or 'business'")
            profile.buyer_type = BuyerProfile.to_db_type(buyer_type)
        if business_name is not None:
            profile.business_name = require_non_empty(business_name, "business_name")
        profile.save()
        return profile

    @staticmethod
    def get_profile(user_id):
        user = AccountService.get_user(user_id)
        if user is None:
            return None
        return getattr(user, "buyer_profile", None)

    @staticmethod
    def get_order_history(buyer_id):
        user = AccountService.get_user(buyer_id)
        if user is None:
            raise BusinessRuleError(f"User with id {buyer_id} does not exist")
        if not user.is_active:
            raise BusinessRuleError(f"User {user.username} is deactivated")
        if not user.is_buyer():
            raise BusinessRuleError("Only buyers can view buyer orders")
        return Order.objects.filter(buyer__user_id=buyer_id).order_by("-placed_at")

    @staticmethod
    def search_buyers(query):
        q = query.lower()
        return [
            u for u in User.objects.filter(
                role_ref__role_code="BUYER", is_active=True
            )
            if q in u.full_name.lower() or q in u.username.lower()
        ]