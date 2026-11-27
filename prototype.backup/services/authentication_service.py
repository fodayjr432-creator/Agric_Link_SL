"""Authentication service: registration, login, role management, deactivation."""

from typing import Optional, List
from config import generate_id
from models.user import User, FarmerProfile, BuyerProfile, TransporterProfile
from repositories.user_repository import UserRepository
from validation.validators import (
    require_non_empty,
    require_valid_email,
    require_valid_phone,
    require_valid_role,
    ValidationError,
)
from validation.business_rules import BusinessRules, BusinessRuleError


class AuthenticationService:
    def __init__(self, user_repo: UserRepository, rules: BusinessRules):
        self.user_repo = user_repo
        self.rules = rules

    def register(
        self,
        username: str,
        email: str,
        password: str,
        role: str,
        phone: str,
        full_name: str,
        district: str,
    ) -> User:
        username = require_non_empty(username, "username")
        email = require_valid_email(email)
        password = require_non_empty(password, "password")
        role = require_valid_role(role)
        phone = require_valid_phone(phone)
        full_name = require_non_empty(full_name, "full_name")
        district = require_non_empty(district, "district")

        if self.user_repo.get_by_username(username):
            raise BusinessRuleError(f"Username '{username}' is already taken")
        if self.user_repo.get_by_email(email):
            raise BusinessRuleError(f"Email '{email}' is already registered")

        user_id = generate_id("usr_")
        # simple salted hash simulation (prototype only, not production-grade)
        password_hash = f"sha256:${password}"

        user = User(
            id=user_id,
            username=username,
            email=email,
            password_hash=password_hash,
            role=role,
            phone=phone,
            full_name=full_name,
            district=district,
        )
        self.user_repo.add(user)

        # Create role-specific profile
        if role == "farmer":
            profile = FarmerProfile(
                id=generate_id("farmer_"),
                user_id=user_id,
                farm_location="",
                community="",
            )
        elif role == "buyer":
            profile = BuyerProfile(
                id=generate_id("buyer_"),
                user_id=user_id,
                buyer_type="individual",
            )
        elif role == "transporter":
            profile = TransporterProfile(
                id=generate_id("transporter_"),
                user_id=user_id,
                vehicle_type="",
                vehicle_capacity_kg=0.0,
            )
        else:
            profile = None

        # Attach profile for convenience
        setattr(user, "profile", profile)
        return user

    def authenticate(self, username: str, password: str) -> Optional[User]:
        user = self.user_repo.get_by_username(username)
        if user is None:
            return None
        expected_hash = f"sha256:${password}"
        if user.password_hash != expected_hash:
            return None
        if not user.is_active:
            return None
        return user

    def get_user(self, user_id: str) -> Optional[User]:
        return self.user_repo.get(user_id)

    def get_all_users(self) -> List[User]:
        return self.user_repo.get_all()

    def deactivate_account(self, user_id: str, actor_id: str) -> User:
        user = self.rules.require_active_user(user_id)
        user.deactivate()
        self.user_repo.update(user)
        return user

    def update_user(
        self,
        user_id: str,
        email: Optional[str] = None,
        phone: Optional[str] = None,
        full_name: Optional[str] = None,
        district: Optional[str] = None,
    ) -> User:
        from validation.validators import require_valid_email, require_valid_phone, require_non_empty
        user = self.rules.require_active_user(user_id)
        if email is not None:
            user.email = require_valid_email(email)
        if phone is not None:
            user.phone = require_valid_phone(phone)
        if full_name is not None:
            user.full_name = require_non_empty(full_name, "full_name")
        if district is not None:
            user.district = require_non_empty(district, "district")
        user.touch()
        self.user_repo.update(user)
        return user
