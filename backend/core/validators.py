"""Field and input validators preserving the prototype validation rules."""
from decimal import Decimal
from typing import Optional


class ValidationError(ValueError):
    """Raised when input fails validation."""


def require_non_empty(value: str, field_name: str) -> str:
    if value is None or str(value).strip() == "":
        raise ValidationError(f"{field_name} is required and cannot be empty")
    return str(value).strip()


def require_positive_number(value, field_name: str) -> Decimal:
    try:
        num = Decimal(str(value))
    except (TypeError, ValueError, ArithmeticError):
        raise ValidationError(f"{field_name} must be a valid number")
    if num <= 0:
        raise ValidationError(f"{field_name} must be greater than zero")
    return num


def require_non_negative_number(value, field_name: str) -> Decimal:
    try:
        num = Decimal(str(value))
    except (TypeError, ValueError, ArithmeticError):
        raise ValidationError(f"{field_name} must be a valid number")
    if num < 0:
        raise ValidationError(f"{field_name} cannot be negative")
    return num


def require_valid_role(role: str) -> str:
    from .constants import USER_ROLES
    if role not in USER_ROLES:
        raise ValidationError(
            f"Invalid role '{role}'. Allowed roles: {', '.join(USER_ROLES)}"
        )
    return role


def require_valid_email(email: str) -> str:
    email = require_non_empty(email, "email")
    if "@" not in email or "." not in email.split("@")[-1]:
        raise ValidationError("Invalid email format")
    return email


def require_valid_phone(phone: str) -> str:
    phone = require_non_empty(phone, "phone")
    digits = "".join(ch for ch in phone if ch.isdigit() or ch == "+")
    if len(digits) < 7:
        raise ValidationError("Phone number is too short")
    return phone
