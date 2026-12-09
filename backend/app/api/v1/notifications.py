"""Notifications & Announcements REST API endpoints (/api/v1/notifications)."""

from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import desc, func, select, update
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.auth import User
from app.models.system import Announcement, Notification
from app.permissions.rbac import SUPERVISOR_AND_ABOVE, get_current_user, require_roles

router = APIRouter(prefix="/notifications", tags=["Notifications"])


class NotificationOut(BaseModel):
    id: int
    title: str
    message: str
    category: str
    is_read: bool
    created_at: datetime


class AnnouncementCreate(BaseModel):
    title: str = Field(min_length=4, max_length=200)
    body: str = Field(min_length=5, max_length=3000)
    department_id: int | None = None


class AnnouncementOut(BaseModel):
    id: int
    title: str
    body: str
    department_id: int | None = None
    is_active: bool
    created_at: datetime


@router.get("", response_model=list[NotificationOut])
def list_my_notifications(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[NotificationOut]:
    """List notifications for the authenticated user."""
    rows = db.scalars(
        select(Notification)
        .where(Notification.user_id == current_user.id)
        .order_by(desc(Notification.created_at))
        .limit(50)
    ).all()
    return [
        NotificationOut(
            id=n.id,
            title=n.title,
            message=n.message,
            category=n.category,
            is_read=n.is_read,
            created_at=n.created_at,
        )
        for n in rows
    ]


@router.get("/unread-count")
def get_unread_count(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, int]:
    """Return unread notification count."""
    cnt = (
        db.scalar(
            select(func.count(Notification.id)).where(
                Notification.user_id == current_user.id, Notification.is_read.is_(False)
            )
        )
        or 0
    )
    return {"unread_count": cnt}


@router.post("/{notification_id}/read")
def mark_as_read(
    notification_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    """Mark a single notification as read."""
    notif = db.scalar(
        select(Notification).where(
            Notification.id == notification_id, Notification.user_id == current_user.id
        )
    )
    if notif is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Notification not found.")
    notif.is_read = True
    db.commit()
    return {"detail": "Marked as read"}


@router.post("/read-all")
def mark_all_read(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    """Mark all notifications as read for current user."""
    db.execute(
        update(Notification)
        .where(Notification.user_id == current_user.id, Notification.is_read.is_(False))
        .values(is_read=True)
    )
    db.commit()
    return {"detail": "All notifications marked as read"}


@router.get("/announcements", response_model=list[AnnouncementOut])
def list_announcements(db: Session = Depends(get_db)) -> list[AnnouncementOut]:
    """List active municipal announcements."""
    rows = db.scalars(
        select(Announcement)
        .where(Announcement.is_active.is_(True))
        .order_by(desc(Announcement.created_at))
        .limit(20)
    ).all()
    return [
        AnnouncementOut(
            id=a.id,
            title=a.title,
            body=a.body,
            department_id=a.department_id,
            is_active=a.is_active,
            created_at=a.created_at,
        )
        for a in rows
    ]


@router.post("/announcements", response_model=AnnouncementOut, status_code=status.HTTP_201_CREATED)
def create_announcement(
    payload: AnnouncementCreate,
    actor: User = Depends(require_roles(*SUPERVISOR_AND_ABOVE)),
    db: Session = Depends(get_db),
) -> AnnouncementOut:
    """Publish a municipal announcement."""
    ann = Announcement(
        title=payload.title.strip(),
        body=payload.body.strip(),
        department_id=payload.department_id,
        published_by_id=actor.id,
    )
    db.add(ann)
    db.commit()
    db.refresh(ann)
    return AnnouncementOut(
        id=ann.id,
        title=ann.title,
        body=ann.body,
        department_id=ann.department_id,
        is_active=ann.is_active,
        created_at=ann.created_at,
    )
