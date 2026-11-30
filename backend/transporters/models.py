"""Transporter management models (mapped onto ``agrilink.transporter_profiles``)."""
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from accounts.models import User
from core.constants import TRANSPORTER_AVAILABILITY


class TransporterProfile(models.Model):
    """Extended profile for a transporter user (one-to-one with ``users``)."""

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        primary_key=True,
        related_name="transporter_profile",
        db_column="transporter_id",
    )
    vehicle_type = models.CharField(max_length=80, db_column="vehicle_type")
    vehicle_capacity_kg = models.DecimalField(
        max_digits=12, decimal_places=2, db_column="vehicle_capacity_kg"
    )
    operating_locations = models.TextField(default="", db_column="operating_locations")
    availability_status = models.CharField(
        max_length=20,
        choices=[(s, s) for s in TRANSPORTER_AVAILABILITY],
        default="available",
        db_column="availability_status",
    )
    created_at = models.DateTimeField(default=timezone.now, db_column="created_at")
    updated_at = models.DateTimeField(default=timezone.now, db_column="updated_at")

    class Meta:
        managed = False
        db_table = "transporter_profiles"
        verbose_name = _("transporter profile")
        verbose_name_plural = _("transporter profiles")

    def __str__(self):
        return f"TransporterProfile({self.user_id})"