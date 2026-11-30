"""Accounts and authentication models.

These models are mapped 1:1 onto the live Supabase ``agrilink`` schema
(``managed = False``). The database is the source of truth; Django never
creates or alters these tables. See
``docs/database/PHASE_8_2_RECONCILIATION_DESIGN.md`` §1–§3.

Key divergences from the previous Django models:
- ``users`` has no ``is_superuser``/``is_staff``/``first_name``/``last_name``/
  ``date_joined`` columns; those are derived from ``role`` (ADMINISTRATOR).
- ``role`` is not a column; it is ``role_id -> roles.role_code`` exposed as a
  read-only, case-folded (lowercase) property.
- ``password`` is stored in ``password_hash``; ``last_login`` in
  ``last_login_at``; ``created_at`` is the join date.
"""
import uuid

from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.contrib.auth.models import BaseUserManager
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from core.constants import USER_ROLES

# Role codes stored in ``agrilink.roles.role_code`` (UPPERCASE).
ROLE_FARMER = "FARMER"
ROLE_BUYER = "BUYER"
ROLE_TRANSPORTER = "TRANSPORTER"
ROLE_ADMINISTRATOR = "ADMINISTRATOR"


class Role(models.Model):
    """Reference table ``agrilink.roles`` (read-only)."""

    role_id = models.SmallIntegerField(primary_key=True, db_column="role_id")
    role_code = models.CharField(max_length=30, db_column="role_code")
    role_name = models.CharField(max_length=60, db_column="role_name")
    description = models.TextField(null=True, blank=True, db_column="description")
    created_at = models.DateTimeField(db_column="created_at")

    class Meta:
        managed = False
        db_table = "roles"
        verbose_name = _("role")
        verbose_name_plural = _("roles")

    def __str__(self):
        return self.role_code


class UserManager(BaseUserManager):
    """Creates users mapped onto ``agrilink.users`` with PBKDF2 hashes."""

    def _role_ref(self, role):
        code = str(role).upper()
        if code not in {ROLE_FARMER, ROLE_BUYER, ROLE_TRANSPORTER, ROLE_ADMINISTRATOR}:
            raise ValueError(f"Invalid role '{role}'")
        return Role.objects.get(role_code=code)

    def create_user(
        self,
        username,
        email,
        password=None,
        role="buyer",
        phone="",
        full_name="",
        district="",
        **extra_fields,
    ):
        if not username:
            raise ValueError("username is required")
        if not email:
            raise ValueError("email is required")
        user = self.model(
            username=username,
            email=self.normalize_email(email),
            role_ref=self._role_ref(role),
            phone=phone,
            full_name=full_name,
            district=district,
            **extra_fields,
        )
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, username, email, password=None, **extra_fields):
        extra_fields.setdefault("role", "administrator")
        return self.create_user(username, email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    """Central user account mapped onto ``agrilink.users`` (``managed=False``)."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, db_column="user_id")
    role_ref = models.ForeignKey(
        Role,
        on_delete=models.PROTECT,
        related_name="+",
        db_column="role_id",
    )
    username = models.CharField(max_length=80, unique=True, db_column="username")
    email = models.EmailField(max_length=254, unique=True, db_column="email")
    password = models.TextField(db_column="password_hash")
    phone = models.CharField(max_length=25, unique=True, db_column="phone")
    full_name = models.CharField(max_length=160, db_column="full_name")
    district = models.CharField(max_length=100, db_column="district")
    is_active = models.BooleanField(default=True, db_column="is_active")
    last_login = models.DateTimeField(null=True, blank=True, db_column="last_login_at")
    created_at = models.DateTimeField(default=timezone.now, db_column="created_at")
    updated_at = models.DateTimeField(default=timezone.now, db_column="updated_at")

    ROLE_CHOICES = [(r, r) for r in USER_ROLES]

    USERNAME_FIELD = "username"
    REQUIRED_FIELDS = ["email"]

    objects = UserManager()

    class Meta:
        managed = False
        db_table = "users"
        verbose_name = _("user")
        verbose_name_plural = _("users")

    def __str__(self):
        return f"{self.username} ({self.role})"

    # -- Derived, read-only attributes (no backing columns in the DB) ------
    @property
    def role(self):
        """Lowercase role code (e.g. ``'administrator'``)."""
        return self.role_ref.role_code.lower() if self.role_ref_id else None

    @property
    def is_staff(self):
        return self.role == "administrator"

    @property
    def is_superuser(self):
        return self.role == "administrator"

    @property
    def date_joined(self):
        return self.created_at

    def get_full_name(self):
        return self.full_name

    def get_short_name(self):
        return self.full_name

    # -- Role helpers (used by accounts.permissions) ----------------------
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


class UserAddress(models.Model):
    """Read/write mapping of ``agrilink.user_addresses`` (``managed=False``)."""

    address_id = models.BigIntegerField(primary_key=True, db_column="address_id")
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="addresses", db_column="user_id"
    )
    address_label = models.CharField(max_length=50, default="primary", db_column="address_label")
    district = models.CharField(max_length=100, db_column="district")
    community = models.CharField(max_length=140, null=True, blank=True, db_column="community")
    town_or_village = models.CharField(max_length=140, null=True, blank=True, db_column="town_or_village")
    address_details = models.TextField(null=True, blank=True, db_column="address_details")
    latitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True, db_column="latitude")
    longitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True, db_column="longitude")
    is_default = models.BooleanField(default=False, db_column="is_default")
    created_at = models.DateTimeField(default=timezone.now, db_column="created_at")

    class Meta:
        managed = False
        db_table = "user_addresses"
        verbose_name = _("user address")
        verbose_name_plural = _("user addresses")

    def __str__(self):
        return f"UserAddress({self.user_id}:{self.district})"


class AuditLog(models.Model):
    """Read-only mapping of ``agrilink.audit_logs`` (``managed=False``)."""

    audit_log_id = models.BigIntegerField(primary_key=True, db_column="audit_log_id")
    actor_user_id = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name="+", db_column="actor_user_id"
    )
    action = models.CharField(max_length=120, db_column="action")
    entity_name = models.CharField(max_length=120, db_column="entity_name")
    entity_id = models.CharField(max_length=120, null=True, blank=True, db_column="entity_id")
    old_values = models.JSONField(null=True, blank=True, db_column="old_values")
    new_values = models.JSONField(null=True, blank=True, db_column="new_values")
    ip_address = models.GenericIPAddressField(null=True, blank=True, db_column="ip_address")
    user_agent = models.TextField(null=True, blank=True, db_column="user_agent")
    created_at = models.DateTimeField(db_column="created_at")

    class Meta:
        managed = False
        db_table = "audit_logs"
        verbose_name = _("audit log")
        verbose_name_plural = _("audit logs")

    def __str__(self):
        return f"AuditLog({self.action} {self.entity_name}:{self.entity_id})"