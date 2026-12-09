"""Notification emission helper for workflow events."""

from sqlalchemy.orm import Session

from app.models.system import Notification


def emit_notification(
    db: Session, user_id: int, title: str, message: str, category: str = "workflow"
) -> Notification:
    """Create an in-app notification record."""
    notif = Notification(
        user_id=user_id,
        title=title,
        message=message,
        category=category,
    )
    db.add(notif)
    return notif
