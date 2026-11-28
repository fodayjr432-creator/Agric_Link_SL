"""Helpers for writing transactional activity audit records."""


def record_activity(user_id, action, entity_type, entity_id):
    """Persist an audit entry in the caller's database transaction."""
    from notifications.services import NotificationService

    return NotificationService.log_activity(
        user_id=user_id,
        action=action,
        entity_type=entity_type,
        entity_id=str(entity_id),
    )
