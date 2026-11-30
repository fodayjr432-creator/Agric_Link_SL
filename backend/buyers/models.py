"""Buyer management models (mapped onto ``agrilink.buyer_profiles``).

The live schema's ``buyer_type`` CHECK allows
``individual, retailer, wholesaler, processor, institution, other`` — it does
**not** contain ``business``. The frontend/Django concept of a "business" buyer
is mapped explicitly (never silently) onto ``retailer`` via ``BUYER_TYPE_MAP``.
See design doc R1.
"""
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from accounts.models import User

# Stored DB values for ``buyer_profiles.buyer_type`` (source of truth).
DB_BUYER_TYPES = [
    "individual",
    "retailer",
    "wholesaler",
    "processor",
    "institution",
    "other",
]

# Application-level compatibility map: frontend/Django concept -> stored value.
BUYER_TYPE_MAP = {
    "individual": "individual",
    "business": "retailer",
}

# Stored values that represent a "business" buyer in the UI.
BUSINESS_DB_BUYER_TYPES = {"retailer", "wholesaler", "processor", "institution"}


class BuyerProfile(models.Model):
    """Extended profile for a buyer user (one-to-one with ``users``)."""

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        primary_key=True,
        related_name="buyer_profile",
        db_column="buyer_id",
    )
    buyer_type = models.CharField(
        max_length=40,
        choices=[(b, b) for b in DB_BUYER_TYPES],
        default="individual",
        db_column="buyer_type",
    )
    business_name = models.CharField(max_length=180, null=True, blank=True, db_column="business_name")
    created_at = models.DateTimeField(default=timezone.now, db_column="created_at")
    updated_at = models.DateTimeField(default=timezone.now, db_column="updated_at")

    class Meta:
        managed = False
        db_table = "buyer_profiles"
        verbose_name = _("buyer profile")
        verbose_name_plural = _("buyer profiles")

    def __str__(self):
        return f"BuyerProfile({self.user_id})"

    @property
    def is_business(self):
        return self.buyer_type in BUSINESS_DB_BUYER_TYPES

    @staticmethod
    def to_db_type(app_type):
        """Translate an app/frontend buyer type to its stored DB value."""
        return BUYER_TYPE_MAP.get(app_type, app_type)