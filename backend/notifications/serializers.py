"""Notification serializers."""
from rest_framework import serializers

from .models import Notification, ActivityLog


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = (
            "id", "user", "message", "notification_type",
            "is_read", "created_at",
        )
        read_only_fields = fields


class NotificationCreateSerializer(serializers.Serializer):
    user_id = serializers.UUIDField(required=True)
    message = serializers.CharField(required=True)
    notification_type = serializers.CharField(required=False, default="info")


class ActivityLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = ActivityLog
        fields = (
            "id", "user", "action", "entity_type", "entity_id", "created_at",
        )
        read_only_fields = fields
