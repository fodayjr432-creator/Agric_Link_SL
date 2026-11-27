"""Buyer management models."""
import uuid
from django.db import models
from django.utils.translation import gettext_lazy as _

from core.constants import BUYER_TYPES


class BuyerProfile(models.Model):
    """Extended profile for a buyer user (one-to-one with User)."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(
        "accounts.User", on_delete=models.CASCADE, related_name="buyer_profile"
    )
    buyer_type = models.CharField(
        _("buyer type"),
        max_length=20,
        choices=[(b, b) for b in BUYER_TYPES],
        default="individual",
    )
    business_name = models.CharField(_("business name"), max_length=255, blank=True)
    created_at = models.DateTimeField(_("created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("updated at"), auto_now=True)

    class Meta:
        db_table = "buyers_buyerprofile"
        verbose_name = _("buyer profile")
        verbose_name_plural = _("buyer profiles")
        indexes = [
            models.Index(fields=["user"], name="buyers_profile_user_idx"),
        ]

    def __str__(self):
        return f"BuyerProfile({self.user.username})"
