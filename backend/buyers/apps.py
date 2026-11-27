"""Buyers app configuration."""
from django.apps import AppConfig


class BuyersConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "buyers"
    verbose_name = "Buyer Management"
