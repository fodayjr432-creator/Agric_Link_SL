"""Deliveries admin registration."""
from django.contrib import admin
from .models import Delivery


@admin.register(Delivery)
class DeliveryAdmin(admin.ModelAdmin):
    list_display = ("delivery_reference", "fulfilment", "transporter", "status", "estimated_cost")
    list_filter = ("status",)
    search_fields = ("delivery_reference", "fulfilment__order__order_reference")
    readonly_fields = [field.name for field in Delivery._meta.fields]

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
