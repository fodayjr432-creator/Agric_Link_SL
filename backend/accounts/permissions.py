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


class IsBuyerOrFarmerOrAdmin(permissions.BasePermission):
    """Allow these roles to reach views that apply object-level checks."""

    def has_permission(self, request, view):
        user = request.user
        return bool(
            user and user.is_authenticated
            and (user.is_buyer() or user.is_farmer() or user.is_admin())
        )


class IsFarmerOrAdmin(permissions.BasePermission):
    message = "Only farmers or administrators can perform this operation."

    def has_permission(self, request, view):
        user = request.user
        return bool(
            user and user.is_authenticated and (user.is_farmer() or user.is_admin())
        )


class IsBuyerOrTransporterOrAdmin(permissions.BasePermission):
    """Allow delivery participants to reach views that check ownership."""

    def has_permission(self, request, view):
        user = request.user
        return bool(
            user and user.is_authenticated
            and (user.is_buyer() or user.is_transporter() or user.is_admin())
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
