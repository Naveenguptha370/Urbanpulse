"""Road Infrastructure REST API endpoints (/api/v1/roads)."""

from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import desc, func, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.auth import User
from app.models.civic_ops import RoadIssue
from app.models.geo import Location
from app.permissions.rbac import MUNICIPAL_ROLES, get_current_user, require_roles
from app.schemas.civic_ops import RoadIssueCreate, RoadIssueOut, RoadIssueUpdate

router = APIRouter(prefix="/roads", tags=["Road Infrastructure"])


def _to_out(r: RoadIssue) -> RoadIssueOut:
    return RoadIssueOut(
        id=r.id,
        issue_code=r.issue_code,
        zone_id=r.zone_id,
        zone_name=r.zone.name if r.zone else None,
        address_line=r.location.address_line if r.location else None,
        issue_type=r.issue_type,
        severity=r.severity,
        title=r.title,
        description=r.description,
        status=r.status,
        assigned_officer_id=r.assigned_officer_id,
        inspection_notes=r.inspection_notes,
        created_at=r.created_at,
    )


@router.get("/issues", response_model=list[RoadIssueOut])
def list_road_issues(
    status_filter: str | None = Query(default=None, alias="status"),
    severity: str | None = Query(default=None),
    _: User = Depends(require_roles(*MUNICIPAL_ROLES)),
    db: Session = Depends(get_db),
) -> list[RoadIssueOut]:
    """List road damage, pothole, and maintenance issues."""
    q = (
        select(RoadIssue)
        .where(RoadIssue.deleted_at.is_(None))
        .order_by(desc(RoadIssue.created_at))
    )
    if status_filter:
        q = q.where(RoadIssue.status == status_filter)
    if severity:
        q = q.where(RoadIssue.severity == severity)
    return [_to_out(r) for r in db.scalars(q.limit(100)).all()]


@router.post("/issues", response_model=RoadIssueOut, status_code=status.HTTP_201_CREATED)
def create_road_issue(
    payload: RoadIssueCreate,
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> RoadIssueOut:
    """Report road damage or a pothole."""
    loc = Location(
        zone_id=payload.zone_id,
        address_line=payload.address_line.strip(),
        latitude=payload.latitude,
        longitude=payload.longitude,
    )
    db.add(loc)
    db.flush()

    count = db.scalar(select(func.count(RoadIssue.id))) or 0
    code = f"RD-{datetime.now(UTC).year}-{count + 1:04d}"

    issue = RoadIssue(
        issue_code=code,
        zone_id=payload.zone_id,
        location_id=loc.id,
        issue_type=payload.issue_type.strip(),
        severity=payload.severity,
        title=payload.title.strip(),
        description=payload.description.strip(),
    )
    db.add(issue)
    db.commit()
    db.refresh(issue)
    return _to_out(issue)


@router.patch("/issues/{issue_id}", response_model=RoadIssueOut)
def update_road_issue(
    issue_id: int,
    payload: RoadIssueUpdate,
    _: User = Depends(require_roles(*MUNICIPAL_ROLES)),
    db: Session = Depends(get_db),
) -> RoadIssueOut:
    """Update road issue status, inspection notes, or repair assignment."""
    issue = db.scalar(
        select(RoadIssue).where(RoadIssue.id == issue_id, RoadIssue.deleted_at.is_(None))
    )
    if issue is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Road issue not found.")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(issue, field, value)
    db.commit()
    db.refresh(issue)
    return _to_out(issue)


@router.get("/stats")
def get_road_stats(
    _: User = Depends(require_roles(*MUNICIPAL_ROLES)),
    db: Session = Depends(get_db),
) -> dict:
    """Return database-derived road condition summary metrics."""
    rows = db.execute(
        select(RoadIssue.status, func.count(RoadIssue.id))
        .where(RoadIssue.deleted_at.is_(None))
        .group_by(RoadIssue.status)
    ).all()
    by_status = {s: int(c) for s, c in rows}
    total = sum(by_status.values())
    return {
        "total_issues": total,
        "repaired_issues": by_status.get("repaired", 0),
        "open_issues": total - by_status.get("repaired", 0),
        "by_status": [{"status": s, "count": c} for s, c in by_status.items()],
    }
