"""Notification and activity log domain models."""

from typing import Optional
from .base import BaseEntity


class Notification(BaseEntity):
    """An internal notification for a user."""

    def __init__(
        self,
        id: str,
        user_id: str,
        message: str,
        notification_type: str = "info",
        is_read: bool = False,
    ):
        super().__init__(id)
        self.user_id = user_id
        self.message = message
        self.notification_type = notification_type
        self.is_read = is_read

    def mark_read(self):
        self.is_read = True
        self.touch()


class ActivityLog(BaseEntity):
    """An audit trail entry for an important system operation."""

    def __init__(
        self,
        id: str,
        user_id: Optional[str],
        action: str,
        entity_type: str,
        entity_id: str,
    ):
        super().__init__(id)
        self.user_id = user_id
        self.action = action
        self.entity_type = entity_type
        self.entity_id = entity_id
