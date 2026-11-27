"""Role-based permission classes."""
from rest_framework import permissions


class IsAuthenticated(permissions.IsAuthenticated):
    """Explicit authenticated permission."""


class IsFarmer(permissions.BasePermission):
    message = "Only farmers can perform this operation."

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_farmer())


class IsBuyer(permissions.BasePermission):
    message = "Only buyers can perform this operation."

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_buyer())


class IsTransporter(permissions.BasePermission):
    message = "Only transporters can perform this operation."

    def has_permission(self, request, view):
        return bool(
            request.user and request.user.is_authenticated and request.user.is_transporter()
        )


class IsAdministrator(permissions.BasePermission):
    message = "Only administrators can perform this operation."

    def has_permission(self, request, view):
        return bool(
            request.user and request.user.is_authenticated and request.user.is_admin()
        )


class IsOwnerOrAdmin(permissions.BasePermission):
    """Object-level permission: owner of the object or an administrator."""

    def has_object_permission(self, request, view, obj):
        user = request.user
        if not (user and user.is_authenticated):
            return False
        if user.is_admin():
            return True
        owner_id = getattr(obj, "user_id", None) or getattr(obj, "buyer_id", None)
        if owner_id is None:
            return False
        return str(owner_id) == str(user.id)
