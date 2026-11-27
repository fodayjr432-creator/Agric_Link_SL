"""Products app admin registration."""
from django.contrib import admin
from .models import ProductListing


@admin.register(ProductListing)
class ProductListingAdmin(admin.ModelAdmin):
    list_display = ("id", "product_name", "farmer", "category", "quantity_available", "price_per_unit", "is_active")
    list_filter = ("is_active", "category", "unit")
    search_fields = ("product_name", "farmer__user__username")
