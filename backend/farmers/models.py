"""Farmer management models."""
import uuid
from django.db import models
from django.utils.translation import gettext_lazy as _


class FarmerProfile(models.Model):
    """Extended profile for a farmer user (one-to-one with User)."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(
        "accounts.User", on_delete=models.CASCADE, related_name="farmer_profile"
    )
    farm_location = models.CharField(_("farm location"), max_length=255, blank=True)
    farm_size_hectares = models.FloatField(
        _("farm size (hectares)"), null=True, blank=True
    )
    community = models.CharField(_("community"), max_length=255, blank=True)
    created_at = models.DateTimeField(_("created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("updated at"), auto_now=True)

    class Meta:
        db_table = "farmers_farmerprofile"
        verbose_name = _("farmer profile")
        verbose_name_plural = _("farmer profiles")
        indexes = [
            models.Index(fields=["user"], name="farmers_profile_user_idx"),
        ]

    def __str__(self):
        return f"FarmerProfile({self.user.username})"
