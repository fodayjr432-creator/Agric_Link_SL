"""Accounts and authentication models.

Custom user model with role-based access control plus profile models exposed
through the role-specific apps (farmers, buyers, transporters).
"""
import uuid

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _

from core.constants import USER_ROLES


class User(AbstractUser):
    """Central user account supporting role-based access control.

    Extends Django's AbstractUser so production-grade password hashing
    (PBKDF2) and permission machinery are inherited. Role replaces the
    prototype's role string.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    ROLE_CHOICES = [(r, r) for r in USER_ROLES]

    username = models.CharField(
        _("username"),
        max_length=150,
        unique=True,
        help_text="Required. 150 characters or fewer.",
    )
    email = models.EmailField(
        _("email address"),
        max_length=254,
        unique=True,
        help_text="Required. A valid email address.",
    )

    role = models.CharField(
        _("role"),
        max_length=20,
        choices=[(r, r) for r in USER_ROLES],
        help_text="Authorised role of the user",
    )
    phone = models.CharField(_("phone"), max_length=30, blank=True)
    full_name = models.CharField(_("full name"), max_length=255, blank=True)
    district = models.CharField(_("district"), max_length=100, blank=True)

    created_at = models.DateTimeField(_("created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("updated at"), auto_now=True)

    USERNAME_FIELD = "username"
    REQUIRED_FIELDS = ["email", "role"]

    class Meta:
        db_table = "accounts_user"
        verbose_name = _("user")
        verbose_name_plural = _("users")
        indexes = [
            models.Index(fields=["username"], name="accounts_user_username_idx"),
            models.Index(fields=["email"], name="accounts_user_email_idx"),
            models.Index(fields=["role"], name="accounts_user_role_idx"),
            models.Index(fields=["is_active"], name="accounts_user_active_idx"),
        ]

    def __str__(self):
        return f"{self.username} ({self.role})"

    def has_role(self, role):
        return self.role == role

    def is_admin(self):
        return self.role == "administrator"

    def is_farmer(self):
        return self.role == "farmer"

    def is_buyer(self):
        return self.role == "buyer"

    def is_transporter(self):
        return self.role == "transporter"
