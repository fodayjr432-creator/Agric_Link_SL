"""Market prices admin registration."""
from django.contrib import admin
from .models import MarketPrice


@admin.register(MarketPrice)
class MarketPriceAdmin(admin.ModelAdmin):
    list_display = ("product_name", "location", "price_per_unit", "observation_date")
    list_filter = ("product_name", "location")
    search_fields = ("product_name", "location")
