"""Orders admin registration."""
from django.contrib import admin
from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    can_delete = False
    readonly_fields = [field.name for field in OrderItem._meta.fields]


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("order_reference", "buyer", "status", "total_value", "placed_at")
    list_filter = ("status",)
    search_fields = ("order_reference", "buyer__user__username")
    inlines = [OrderItemInline]
    readonly_fields = [field.name for field in Order._meta.fields]

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ("order_item_id", "order", "listing", "farmer", "quantity", "unit_price")
    search_fields = ("order__order_reference", "listing__product_name")
    readonly_fields = [field.name for field in OrderItem._meta.fields]

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
