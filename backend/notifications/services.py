"""Notification and activity-log business service."""
from django.db import transaction

from core.validators import require_non_empty
from .models import Notification, ActivityLog
from accounts.services import AccountService


class NotificationService:
    @staticmethod
    @transaction.atomic
    def notify(user_id, message, notification_type="info"):
        user = AccountService.get_user(user_id)
        if user is None:
            from core.exceptions import BusinessRuleError
            raise BusinessRuleError(f"User with id {user_id} does not exist")
        message = require_non_empty(message, "message")
        notif = Notification.objects.create(
            user=user,
            message=message,
            notification_type=notification_type,
        )
        return notif

    @staticmethod
    def get_notifications_for_user(user_id):
        return Notification.objects.filter(user_id=user_id).order_by("-created_at")

    @staticmethod
    @transaction.atomic
    def mark_read(notification_id, user_id):
        try:
            notif = Notification.objects.get(pk=notification_id, user_id=user_id)
        except Notification.DoesNotExist:
            from core.exceptions import BusinessRuleError
            raise BusinessRuleError(f"Notification {notification_id} not found")
        from django.utils import timezone
        notif.is_read = True
        notif.read_at = timezone.now()
        notif.save(update_fields=["is_read", "read_at"])
        return notif

    @staticmethod
    @transaction.atomic
    def log_activity(user_id, action, entity_type, entity_id):
        user = AccountService.get_user(user_id) if user_id else None
        log = ActivityLog.objects.create(
            user=user,
            action=require_non_empty(action, "action"),
            entity_type=require_non_empty(entity_type, "entity_type"),
            entity_id=require_non_empty(entity_id, "entity_id"),
        )
        return log

    @staticmethod
    def get_activity_logs():
        return ActivityLog.objects.all().order_by("-created_at")
