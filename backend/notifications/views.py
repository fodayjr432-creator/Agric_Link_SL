"""Notification views."""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from accounts.permissions import IsAdministrator, IsAuthenticated
from core.audit import record_activity
from core.exceptions import BusinessRuleError
from .models import Notification
from .serializers import (
    NotificationSerializer,
    NotificationCreateSerializer,
    ActivityLogSerializer,
)
from .services import NotificationService


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def my_notifications(request):
    user = request.user
    if not user.is_authenticated:
        return Response({"error": "Authentication required"}, status=401)
    notifications = NotificationService.get_notifications_for_user(user.id)
    return Response(NotificationSerializer(notifications, many=True).data)


@api_view(["POST"])
@permission_classes([IsAdministrator])
def send_notification(request):
    serializer = NotificationCreateSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    try:
        notif = NotificationService.notify(
            user_id=serializer.validated_data["user_id"],
            message=serializer.validated_data["message"],
            notification_type=serializer.validated_data.get("notification_type", "info"),
        )
    except ValueError as exc:
        return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    record_activity(request.user.id, "notification_sent", "notification", notif.id)
    return Response(NotificationSerializer(notif).data, status=status.HTTP_201_CREATED)


@api_view(["PATCH"])
@permission_classes([])
def mark_notification_read(request, notification_id):
    user = request.user
    if not user.is_authenticated:
        return Response({"error": "Authentication required"}, status=401)
    try:
        notif = NotificationService.mark_read(notification_id, user.id)
    except BusinessRuleError as exc:
        return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(NotificationSerializer(notif).data)


@api_view(["GET"])
@permission_classes([IsAdministrator])
def activity_logs(request):
    logs = NotificationService.get_activity_logs()
    return Response(ActivityLogSerializer(logs, many=True).data)
