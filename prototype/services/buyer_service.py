"""Buyer management service: profiles and order history view."""

from typing import Optional, List
from config import generate_id
from models.user import BuyerProfile, User
from repositories.user_repository import UserRepository
from repositories.order_repository import OrderRepository
from validation.validators import require_non_empty, ValidationError
from validation.business_rules import BusinessRules, BusinessRuleError


class BuyerService:
    def __init__(
        self,
        user_repo: UserRepository,
        order_repo: OrderRepository,
        rules: BusinessRules,
    ):
        self.user_repo = user_repo
        self.order_repo = order_repo
        self.rules = rules

    def create_profile(
        self,
        user_id: str,
        buyer_type: str = "individual",
        business_name: Optional[str] = None,
    ) -> BuyerProfile:
        user = self.rules.require_active_user(user_id)
        self.rules.require_buyer(user)
        buyer_type = require_non_empty(buyer_type, "buyer_type")
        if buyer_type not in ("individual", "business"):
            raise ValueError("buyer_type must be 'individual' or 'business'")

        profile = BuyerProfile(
            id=generate_id("buyerprof_"),
            user_id=user_id,
            buyer_type=buyer_type,
            business_name=business_name,
        )
        setattr(user, "profile", profile)
        return profile

    def update_profile(
        self,
        user_id: str,
        buyer_type: Optional[str] = None,
        business_name: Optional[str] = None,
    ) -> BuyerProfile:
        user = self.rules.require_active_user(user_id)
        self.rules.require_buyer(user)
        profile = getattr(user, "profile", None)
        if profile is None:
            raise BusinessRuleError("Buyer profile not found")
        if buyer_type is not None:
            if buyer_type not in ("individual", "business"):
                raise ValueError("buyer_type must be 'individual' or 'business'")
            profile.buyer_type = buyer_type
        if business_name is not None:
            profile.business_name = require_non_empty(business_name, "business_name")
        profile.touch()
        return profile

    def get_profile(self, user_id: str) -> Optional[BuyerProfile]:
        user = self.user_repo.get(user_id)
        if user is None:
            return None
        return getattr(user, "profile", None)

    def get_order_history(self, buyer_id: str) -> List:
        self.rules.require_active_user(buyer_id)
        return self.order_repo.get_by_buyer(buyer_id)

    def search_buyers(self, query: str) -> List[User]:
        q = query.lower()
        return [
            u for u in self.user_repo.get_by_role("buyer")
            if q in u.full_name.lower() or q in u.username.lower()
        ]
