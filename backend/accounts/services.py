"""Accounts business service (registration, authentication, profile management).

Preserves the prototype AuthenticationService business rules, now backed by
Django ORM within database transactions.
"""
from django.db import transaction
from django.contrib.auth import authenticate

from core.exceptions import BusinessRuleError
from core.validators import (
    require_non_empty,
    require_valid_email,
    require_valid_phone,
)
from .models import User


class AccountService:
    @staticmethod
    @transaction.atomic
    def register(username, email, password, role, phone, full_name, district):
        username = require_non_empty(username, "username")
        email = require_valid_email(email)
        password = require_non_empty(password, "password")
        phone = require_valid_phone(phone)
        full_name = require_non_empty(full_name, "full_name")
        district = require_non_empty(district, "district")

        if User.objects.filter(username=username).exists():
            raise BusinessRuleError(f"Username '{username}' is already taken")
        if User.objects.filter(email=email).exists():
            raise BusinessRuleError(f"Email '{email}' is already registered")

        valid_roles = dict(User.ROLE_CHOICES).keys()
        if role not in valid_roles:
            raise BusinessRuleError(f"Invalid role '{role}'")

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            role=role,
            phone=phone,
            full_name=full_name,
            district=district,
        )
        return user

    @staticmethod
    def authenticate(username, password):
        user = authenticate(username=username, password=password)
        if user is None:
            return None
        if not user.is_active:
            return None
        return user

    @staticmethod
    def get_user(user_id):
        try:
            return User.objects.get(pk=user_id)
        except User.DoesNotExist:
            return None

    @staticmethod
    def get_all_users():
        return User.objects.all()

    @staticmethod
    @transaction.atomic
    def deactivate_account(user_id, actor_id):
        user = AccountService.get_user(user_id)
        if user is None:
            raise BusinessRuleError(f"User with id {user_id} does not exist")
        if not user.is_active:
            raise BusinessRuleError(f"User {user.username} is already deactivated")
        user.is_active = False
        user.save(update_fields=["is_active", "updated_at"])
        return user

    @staticmethod
    @transaction.atomic
    def update_user(user_id, email=None, phone=None, full_name=None, district=None):
        user = AccountService.get_user(user_id)
        if user is None:
            raise BusinessRuleError(f"User with id {user_id} does not exist")
        if not user.is_active:
            raise BusinessRuleError(f"User {user.username} is deactivated")
        if email is not None:
            user.email = require_valid_email(email)
        if phone is not None:
            user.phone = require_valid_phone(phone)
        if full_name is not None:
            user.full_name = require_non_empty(full_name, "full_name")
        if district is not None:
            user.district = require_non_empty(district, "district")
        user.save()
        return user
