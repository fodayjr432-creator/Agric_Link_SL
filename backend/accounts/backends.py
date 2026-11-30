"""Custom authentication backend for the ``agrilink.users`` schema.

``agrilink.users`` stores PBKDF2 hashes in ``password_hash`` and has no
``is_superuser``/``is_staff`` columns, so Django's default ModelBackend (which
queries ``auth_user`` and checks ``is_active``/``password``) is replaced. See
design doc R3.
"""
from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import check_password


class AgrilinkDatabaseBackend:
    """Authenticate against ``agrilink.users`` using ``check_password``."""

    def authenticate(self, request, username=None, password=None, **kwargs):
        UserModel = get_user_model()
        if username is None:
            username = kwargs.get(UserModel.USERNAME_FIELD)
        if username is None or password is None:
            return None
        try:
            user = UserModel.objects.get(**{UserModel.USERNAME_FIELD: username})
        except UserModel.DoesNotExist:
            return None
        except UserModel.MultipleObjectsReturned:
            return None
        if not user.is_active:
            return None
        try:
            valid = check_password(password, user.password)
        except Exception:
            # Unparseable/foreign hash format -> treat as invalid credential.
            return None
        return user if valid else None

    def get_user(self, user_id):
        UserModel = get_user_model()
        try:
            return UserModel.objects.get(pk=user_id)
        except UserModel.DoesNotExist:
            return None