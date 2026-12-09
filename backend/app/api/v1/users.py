"""User and Citizen profile endpoints (/api/v1/users)."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.auth import User
from app.permissions.rbac import get_current_user
from app.schemas.citizen import (
    CitizenActivitySummary,
    CitizenProfileResponse,
    CitizenProfileUpdate,
)
from app.services.citizen_service import (
    format_profile,
    get_or_create_profile,
    update_citizen_profile,
)

router = APIRouter(prefix="/users", tags=["Users & Citizens"])


@router.get("/me/profile", response_model=CitizenProfileResponse)
def get_my_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CitizenProfileResponse:
    """Return current user's citizen profile and preferences."""
    profile = get_or_create_profile(db, current_user)
    return format_profile(current_user, profile)


@router.patch("/me/profile", response_model=CitizenProfileResponse)
def patch_my_profile(
    payload: CitizenProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CitizenProfileResponse:
    """Update current user's profile, address, and notification preferences."""
    return update_citizen_profile(db, current_user, payload)


@router.get("/me/activity", response_model=CitizenActivitySummary)
def get_my_activity(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CitizenActivitySummary:
    """Return personal complaint and notification counts for the current user."""
    from sqlalchemy import func, select

    from app.models.complaint import Complaint, ComplaintStatus

    total = (
        db.scalar(
            select(func.count(Complaint.id)).where(
                Complaint.citizen_id == current_user.id, Complaint.deleted_at.is_(None)
            )
        )
        or 0
    )
    resolved = (
        db.scalar(
            select(func.count(Complaint.id)).where(
                Complaint.citizen_id == current_user.id,
                Complaint.deleted_at.is_(None),
                Complaint.status.in_(
                    [
                        ComplaintStatus.RESOLVED.value,
                        ComplaintStatus.VERIFIED.value,
                        ComplaintStatus.CLOSED.value,
                    ]
                ),
            )
        )
        or 0
    )
    return CitizenActivitySummary(
        total_complaints=total,
        open_complaints=max(0, total - resolved),
        resolved_complaints=resolved,
        unread_notifications=0,
    )
