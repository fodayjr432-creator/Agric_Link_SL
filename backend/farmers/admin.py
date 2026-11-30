"""Farmer admin registration."""
from django.contrib import admin

from .models import FarmerProfile


@admin.register(FarmerProfile)
class FarmerProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "farm_location", "community", "created_at")
    search_fields = ("user__username", "user__full_name", "farm_location")

    def has_add_permission(self, request):
        return False