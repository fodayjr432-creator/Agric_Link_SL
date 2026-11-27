"""Notification and activity log models."""
import uuid
from django.db import models
from django.utils.translation import gettext_lazy as _


class Notification(models.Model):
    """An internal notification for a user."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        "accounts.User", on_delete=models.CASCADE, related_name="notifications"
    )
    message = models.TextField(_("message"))
    notification_type = models.CharField(_("type"), max_length=30, default="info")
    is_read = models.BooleanField(_("is read"), default=False)
    created_at = models.DateTimeField(_("created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("updated at"), auto_now=True)

    class Meta:
        db_table = "notifications_notification"
        verbose_name = _("notification")
        verbose_name_plural = _("notifications")
        indexes = [
            models.Index(fields=["user"], name="notif_notif_user_idx"),
            models.Index(fields=["is_read"], name="notif_notif_read_idx"),
        ]

    def __str__(self):
        return f"Notification({self.user_id})"


class ActivityLog(models.Model):
    """An audit trail entry for an important system operation."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        related_name="activity_logs",
        null=True,
        blank=True,
    )
    action = models.CharField(_("action"), max_length=255)
    entity_type = models.CharField(_("entity type"), max_length=100)
    entity_id = models.CharField(_("entity id"), max_length=255)
    created_at = models.DateTimeField(_("created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("updated at"), auto_now=True)

    class Meta:
        db_table = "notifications_activitylog"
        verbose_name = _("activity log")
        verbose_name_plural = _("activity logs")
        indexes = [
            models.Index(fields=["user"], name="notif_act_user_idx"),
            models.Index(fields=["entity_type", "entity_id"], name="notif_act_entity_idx"),
        ]

    def __str__(self):
        return f"ActivityLog({self.action} {self.entity_type}:{self.entity_id})"
