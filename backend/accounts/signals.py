"""Profile signals.

The live ``agrilink`` profile tables have NOT NULL / CHECK columns that an
empty auto-created profile would violate (e.g. ``transporter_profiles`` requires
``vehicle_capacity_kg > 0`` and ``vehicle_type``; ``farmer_profiles`` requires
``farm_location``). Auto-creating blank profiles on registration is therefore
disabled; role profiles are created explicitly through the profile endpoints
(``POST /farmers/profile/``, ``/buyers/profile/``, ``/transporters/profile/``),
which use ``update_or_create`` and supply the required fields.

This is a documented, intentional contract change from the previous behaviour.
"""
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import User


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    # Intentionally a no-op: profiles are created explicitly (see module docstring).
    return