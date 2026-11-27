"""Profile signals: auto-create role-specific profile on user registration.

Mirrors the prototype behaviour where registration attaches a role-specific
profile to the user.
"""
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import User


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if not created:
        return
    if instance.is_farmer():
        from farmers.models import FarmerProfile
        FarmerProfile.objects.create(user=instance)
    elif instance.is_buyer():
        from buyers.models import BuyerProfile
        BuyerProfile.objects.create(user=instance)
    elif instance.is_transporter():
        from transporters.models import TransporterProfile
        TransporterProfile.objects.create(user=instance)
