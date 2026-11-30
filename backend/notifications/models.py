"""Notification and activity log models.

Mapped onto ``agrilink.notifications`` and ``agrilink.activity_logs``
(``managed = False``). ``notifications.read_at`` replaces the old
``updated_at``; ``activity_logs`` uses a bigint PK and a ``details`` jsonb
column. See design doc §1.13–1.14.
"""
import uuid

from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from accounts.models import User


class Notification(models.Model):
    """An internal notification for a user."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, db_column="notification_id")
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="notifications", db_column="user_id"
    )
    message = models.TextField(db_column="message")
    notification_type = models.CharField(max_length=40, default="info", db_column="notification_type")
    is_read = models.BooleanField(default=False, db_column="is_read")
    created_at = models.DateTimeField(default=timezone.now, db_column="created_at")
    read_at = models.DateTimeField(null=True, blank=True, db_column="read_at")

    class Meta:
        managed = False
        db_table = "notifications"
        verbose_name = _("notification")
        verbose_name_plural = _("notifications")

    def __str__(self):
        return f"Notification({self.user_id})"


class ActivityLog(models.Model):
    """An audit trail entry for an important system operation."""

    id = models.BigIntegerField(primary_key=True, db_column="activity_log_id")
    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        related_name="activity_logs",
        null=True,
        blank=True,
        db_column="user_id",
    )
    action = models.CharField(max_length=160, db_column="action")
    entity_type = models.CharField(max_length=100, db_column="entity_type")
    entity_id = models.CharField(max_length=100, db_column="entity_id")
    details = models.JSONField(null=True, blank=True, db_column="details")
    created_at = models.DateTimeField(default=timezone.now, db_column="created_at")

    class Meta:
        managed = False
        db_table = "activity_logs"
        verbose_name = _("activity log")
        verbose_name_plural = _("activity logs")

    def __str__(self):
        return f"ActivityLog({self.action} {self.entity_type}:{self.entity_id})"