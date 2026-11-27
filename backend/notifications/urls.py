"""Notification URL routing."""
from django.urls import path

from . import views

urlpatterns = [
    path("notifications/", views.my_notifications, name="notifications-mine"),
    path("notifications/send/", views.send_notification, name="notifications-send"),
    path("notifications/<uuid:notification_id>/read/", views.mark_notification_read, name="notification-mark-read"),
    path("activity-logs/", views.activity_logs, name="activity-logs"),
]
