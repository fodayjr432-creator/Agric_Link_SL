"""Buyer admin registration."""
from django.contrib import admin
from .models import BuyerProfile


@admin.register(BuyerProfile)
class BuyerProfileAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "buyer_type", "business_name", "created_at")
    search_fields = ("user__username", "user__full_name", "business_name")
