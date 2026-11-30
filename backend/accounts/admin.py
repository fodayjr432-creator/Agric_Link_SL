"""Accounts admin registration.

``agrilink.users`` has no ``is_staff``/``is_superuser``/``role`` columns
(``role`` is a read-only property, ``is_staff``/``is_superuser`` are derived),
so the Django ``UserAdmin`` (which filters on those) is not used. Only real
model fields are referenced.
"""
from django.contrib import admin

from .models import User, UserAddress, AuditLog


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ("username", "email", "role", "full_name", "district", "is_active")
    list_filter = ("is_active",)
    search_fields = ("username", "email", "full_name")
    readonly_fields = ("id", "created_at", "updated_at", "last_login")

    def has_add_permission(self, request):
        return False


@admin.register(UserAddress)
class UserAddressAdmin(admin.ModelAdmin):
    list_display = ("address_id", "user", "address_label", "district", "is_default")
    search_fields = ("user__username", "district")


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ("audit_log_id", "actor_user_id", "action", "entity_name", "created_at")
    search_fields = ("action", "entity_name", "entity_id")

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False