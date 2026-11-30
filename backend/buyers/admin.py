"""Buyer admin registration."""
from django.contrib import admin

from .models import BuyerProfile


@admin.register(BuyerProfile)
class BuyerProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "buyer_type", "business_name", "created_at")
    list_filter = ("buyer_type",)
    search_fields = ("user__username", "user__full_name", "business_name")

    def has_add_permission(self, request):
        return False