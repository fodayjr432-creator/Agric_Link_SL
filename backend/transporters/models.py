"""Transporter management models."""
import uuid
from django.db import models
from django.utils.translation import gettext_lazy as _

from core.constants import TRANSPORTER_AVAILABILITY


class TransporterProfile(models.Model):
    """Extended profile for a transporter user (one-to-one with User)."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(
        "accounts.User", on_delete=models.CASCADE, related_name="transporter_profile"
    )
    vehicle_type = models.CharField(_("vehicle type"), max_length=100, blank=True)
    vehicle_capacity_kg = models.FloatField(
        _("vehicle capacity (kg)"), default=0.0
    )
    operating_locations = models.CharField(
        _("operating locations"), max_length=255, blank=True
    )
    availability_status = models.CharField(
        _("availability status"),
        max_length=20,
        choices=[(s, s) for s in TRANSPORTER_AVAILABILITY],
        default="available",
    )
    created_at = models.DateTimeField(_("created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("updated at"), auto_now=True)

    class Meta:
        db_table = "transporters_transporterprofile"
        verbose_name = _("transporter profile")
        verbose_name_plural = _("transporter profiles")
        indexes = [
            models.Index(fields=["user"], name="transporters_profile_user_idx"),
            models.Index(
                fields=["availability_status"], name="trans_profile_avail_idx"
            ),
        ]

    def __str__(self):
        return f"TransporterProfile({self.user.username})"
