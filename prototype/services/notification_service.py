"""Notification service: internal notifications and activity logging."""

from typing import Optional, List
from config import generate_id
from models.notification import Notification, ActivityLog
from repositories.base_repository import BaseRepository


class NotificationService:
    def __init__(self, notif_repo: BaseRepository, activity_repo: BaseRepository):
        self.notif_repo = notif_repo
        self.activity_repo = activity_repo

    def notify(self, user_id: str, message: str, notification_type: str = "info") -> Notification:
        notif = Notification(
            id=generate_id("ntf_"),
            user_id=user_id,
            message=message,
            notification_type=notification_type,
        )
        self.notif_repo.add(notif)
        return notif

    def get_notifications_for_user(self, user_id: str) -> List[Notification]:
        return [n for n in self.notif_repo.get_all() if n.user_id == user_id]

    def mark_read(self, notification_id: str) -> Notification:
        notif = self.notif_repo.get(notification_id)
        if notif is None:
            raise KeyError(f"Notification {notification_id} not found")
        notif.mark_read()
        self.notif_repo.update(notif)
        return notif

    def log_activity(
        self,
        user_id: Optional[str],
        action: str,
        entity_type: str,
        entity_id: str,
    ) -> ActivityLog:
        log = ActivityLog(
            id=generate_id("act_"),
            user_id=user_id,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
        )
        self.activity_repo.add(log)
        return log

    def get_activity_logs(self) -> List[ActivityLog]:
        return self.activity_repo.get_all()
