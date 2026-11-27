"""Deliveries admin registration."""
from django.contrib import admin
from .models import Delivery


@admin.register(Delivery)
class DeliveryAdmin(admin.ModelAdmin):
    list_display = ("delivery_reference", "order", "transporter", "status", "estimated_cost")
    list_filter = ("status",)
    search_fields = ("delivery_reference", "order__order_reference")
