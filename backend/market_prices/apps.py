"""Market prices app configuration."""
from django.apps import AppConfig


class MarketPricesConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "market_prices"
    verbose_name = "Market Price Intelligence"
