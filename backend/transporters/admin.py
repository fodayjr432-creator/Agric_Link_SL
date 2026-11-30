"""Transporter admin registration."""
from django.contrib import admin

from .models import TransporterProfile


@admin.register(TransporterProfile)
class TransporterProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "vehicle_type", "vehicle_capacity_kg", "availability_status")
    list_filter = ("availability_status",)
    search_fields = ("user__username", "user__full_name")

    def has_add_permission(self, request):
        return False