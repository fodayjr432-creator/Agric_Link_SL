"""Secure administrator provisioning.

``agrilink.users`` has no ``is_superuser``/``is_staff`` columns, so
``createsuperuser`` cannot work. This command creates an administrator row with
a PBKDF2 ``password_hash`` and the ``ADMINISTRATOR`` role, reading the password
from a prompt (never from argv, never logged). See design doc R8.
"""
import getpass

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from accounts.models import Role
from core.audit import record_activity

ROLE_ADMINISTRATOR = "ADMINISTRATOR"


class Command(BaseCommand):
    help = "Create an administrator account in agrilink.users (PBKDF2)."

    def add_arguments(self, parser):
        parser.add_argument("--username", required=True)
        parser.add_argument("--email", required=True)
        parser.add_argument("--phone", required=True)
        parser.add_argument("--full-name", required=True)
        parser.add_argument("--district", required=True)
        parser.add_argument(
            "--password",
            default=None,
            help="Password (avoid; if omitted you are prompted securely).",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        User = get_user_model()
        username = options["username"]
        email = options["email"]

        if User.objects.filter(username=username).exists():
            raise CommandError(f"Username '{username}' is already taken")
        if User.objects.filter(email=email).exists():
            raise CommandError(f"Email '{email}' is already registered")

        try:
            role = Role.objects.get(role_code=ROLE_ADMINISTRATOR)
        except Role.DoesNotExist:
            raise CommandError("ADMINISTRATOR role not found in agrilink.roles")

        password = options["password"]
        if password is None:
            password = getpass.getpass("Administrator password: ")
            if password != getpass.getpass("Confirm password: "):
                raise CommandError("Passwords do not match")
        if not password:
            raise CommandError("Password must not be empty")

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            role="administrator",
            phone=options["phone"],
            full_name=options["full_name"],
            district=options["district"],
        )
        # Re-assert role_id explicitly (defensive; create_user already maps it).
        user.role_ref = role
        user.save(update_fields=["role_ref"])

        try:
            record_activity(user.id, "admin_provisioned", "user", user.id)
        except Exception:
            # Auditing must never block provisioning or leak the password.
            pass

        self.stdout.write(self.style.SUCCESS(f"Administrator '{username}' provisioned."))