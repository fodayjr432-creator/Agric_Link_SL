"""Farmer management models (mapped onto ``agrilink.farmer_profiles``)."""
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from accounts.models import User


class FarmerProfile(models.Model):
    """Extended profile for a farmer user (one-to-one with ``users``)."""

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        primary_key=True,
        related_name="farmer_profile",
        db_column="farmer_id",
    )
    farm_location = models.TextField(db_column="farm_location")
    farm_size_hectares = models.DecimalField(
        max_digits=12, decimal_places=2, null=True, blank=True, db_column="farm_size_hectares"
    )
    community = models.CharField(max_length=140, null=True, blank=True, db_column="community")
    created_at = models.DateTimeField(default=timezone.now, db_column="created_at")
    updated_at = models.DateTimeField(default=timezone.now, db_column="updated_at")

    class Meta:
        managed = False
        db_table = "farmer_profiles"
        verbose_name = _("farmer profile")
        verbose_name_plural = _("farmer profiles")

    def __str__(self):
        return f"FarmerProfile({self.user_id})"