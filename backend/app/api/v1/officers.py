"""Field Officers REST API endpoints (/api/v1/officers)."""

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.auth import User
from app.models.department import Officer
from app.models.field_ops import FieldTask
from app.permissions.rbac import MUNICIPAL_ROLES, require_roles

router = APIRouter(prefix="/officers", tags=["Field Officers"])


class OfficerOut(BaseModel):
    id: int
    user_id: int
    full_name: str
    email: str
    department_id: int
    department_name: str
    badge_number: str
    specialization: str | None = None
    is_available: bool
    active_tasks: int = 0


@router.get("", response_model=list[OfficerOut])
def list_officers(
    department_id: int | None = None,
    _: User = Depends(require_roles(*MUNICIPAL_ROLES)),
    db: Session = Depends(get_db),
) -> list[OfficerOut]:
    """List municipal field officers and their active task workload."""
    q = select(Officer).where(Officer.deleted_at.is_(None)).order_by(Officer.id)
    if department_id:
        q = q.where(Officer.department_id == department_id)

    officers = db.scalars(q).all()
    results: list[OfficerOut] = []
    for o in officers:
        active_cnt = (
            db.scalar(
                select(func.count(FieldTask.id)).where(
                    FieldTask.officer_id == o.id,
                    FieldTask.status.in_(["pending", "in_progress"]),
                )
            )
            or 0
        )
        results.append(
            OfficerOut(
                id=o.id,
                user_id=o.user_id,
                full_name=o.user.full_name if o.user else "Officer",
                email=o.user.email if o.user else "",
                department_id=o.department_id,
                department_name=o.department.name if o.department else "",
                badge_number=o.badge_number,
                specialization=o.specialization,
                is_available=o.is_available,
                active_tasks=active_cnt,
            )
        )
    return results
