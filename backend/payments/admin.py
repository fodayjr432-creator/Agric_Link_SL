"""Payments admin registration."""
from django.contrib import admin
from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("payment_reference", "order", "amount", "method", "status", "held", "released")
    list_filter = ("status", "held", "released")
    search_fields = ("payment_reference", "order__order_reference")
