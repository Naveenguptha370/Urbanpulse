"""Water Management REST API endpoints (/api/v1/water)."""

from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import desc, func, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.auth import User
from app.models.civic_ops import WaterIssue
from app.models.geo import Location
from app.permissions.rbac import MUNICIPAL_ROLES, get_current_user, require_roles
from app.schemas.civic_ops import WaterIssueCreate, WaterIssueOut, WaterIssueUpdate

router = APIRouter(prefix="/water", tags=["Water Management"])


def _to_out(w: WaterIssue) -> WaterIssueOut:
    return WaterIssueOut(
        id=w.id,
        issue_code=w.issue_code,
        zone_id=w.zone_id,
        zone_name=w.zone.name if w.zone else None,
        address_line=w.location.address_line if w.location else None,
        issue_type=w.issue_type,
        severity=w.severity,
        title=w.title,
        description=w.description,
        status=w.status,
        assigned_officer_id=w.assigned_officer_id,
        scheduled_maintenance_at=w.scheduled_maintenance_at,
        created_at=w.created_at,
    )


@router.get("/issues", response_model=list[WaterIssueOut])
def list_water_issues(
    status_filter: str | None = Query(default=None, alias="status"),
    severity: str | None = Query(default=None),
    _: User = Depends(require_roles(*MUNICIPAL_ROLES)),
    db: Session = Depends(get_db),
) -> list[WaterIssueOut]:
    """List water leakage, pipeline, and supply issues."""
    q = (
        select(WaterIssue)
        .where(WaterIssue.deleted_at.is_(None))
        .order_by(desc(WaterIssue.created_at))
    )
    if status_filter:
        q = q.where(WaterIssue.status == status_filter)
    if severity:
        q = q.where(WaterIssue.severity == severity)
    return [_to_out(w) for w in db.scalars(q.limit(100)).all()]


@router.post("/issues", response_model=WaterIssueOut, status_code=status.HTTP_201_CREATED)
def create_water_issue(
    payload: WaterIssueCreate,
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> WaterIssueOut:
    """Report a water leakage or pipeline issue."""
    loc = Location(
        zone_id=payload.zone_id,
        address_line=payload.address_line.strip(),
        latitude=payload.latitude,
        longitude=payload.longitude,
    )
    db.add(loc)
    db.flush()

    count = db.scalar(select(func.count(WaterIssue.id))) or 0
    code = f"WTR-{datetime.now(UTC).year}-{count + 1:04d}"

    issue = WaterIssue(
        issue_code=code,
        zone_id=payload.zone_id,
        location_id=loc.id,
        issue_type=payload.issue_type.strip(),
        severity=payload.severity,
        title=payload.title.strip(),
        description=payload.description.strip(),
        scheduled_maintenance_at=payload.scheduled_maintenance_at,
    )
    db.add(issue)
    db.commit()
    db.refresh(issue)
    return _to_out(issue)


@router.patch("/issues/{issue_id}", response_model=WaterIssueOut)
def update_water_issue(
    issue_id: int,
    payload: WaterIssueUpdate,
    _: User = Depends(require_roles(*MUNICIPAL_ROLES)),
    db: Session = Depends(get_db),
) -> WaterIssueOut:
    """Update water issue status, repair assignment, or maintenance schedule."""
    issue = db.scalar(
        select(WaterIssue).where(WaterIssue.id == issue_id, WaterIssue.deleted_at.is_(None))
    )
    if issue is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Water issue not found.")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(issue, field, value)
    db.commit()
    db.refresh(issue)
    return _to_out(issue)


@router.get("/stats")
def get_water_stats(
    _: User = Depends(require_roles(*MUNICIPAL_ROLES)),
    db: Session = Depends(get_db),
) -> dict:
    """Return database-derived water management summary metrics."""
    rows = db.execute(
        select(WaterIssue.status, func.count(WaterIssue.id))
        .where(WaterIssue.deleted_at.is_(None))
        .group_by(WaterIssue.status)
    ).all()
    by_status = {s: int(c) for s, c in rows}
    total = sum(by_status.values())
    return {
        "total_issues": total,
        "resolved_issues": by_status.get("resolved", 0),
        "active_issues": total - by_status.get("resolved", 0),
        "by_status": [{"status": s, "count": c} for s, c in by_status.items()],
    }
