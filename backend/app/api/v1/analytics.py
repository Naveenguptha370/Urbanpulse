"""Database-derived Analytics REST API endpoints (/api/v1/analytics)."""

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.auth import User
from app.models.civic_ops import RoadIssue, WasteCollection, WaterIssue
from app.models.complaint import Complaint, ComplaintCategory, ComplaintStatus
from app.models.department import Department
from app.permissions.rbac import MUNICIPAL_ROLES, require_roles

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/overview")
def get_overview_analytics(
    _: User = Depends(require_roles(*MUNICIPAL_ROLES)),
    db: Session = Depends(get_db),
) -> dict:
    """Return city-wide KPIs and chart series derived from PostgreSQL."""
    total_complaints = (
        db.scalar(select(func.count(Complaint.id)).where(Complaint.deleted_at.is_(None))) or 0
    )
    resolved_statuses = [
        ComplaintStatus.RESOLVED.value,
        ComplaintStatus.VERIFIED.value,
        ComplaintStatus.CLOSED.value,
    ]
    resolved_complaints = (
        db.scalar(
            select(func.count(Complaint.id)).where(
                Complaint.deleted_at.is_(None),
                Complaint.status.in_(resolved_statuses),
            )
        )
        or 0
    )
    pending_complaints = max(0, total_complaints - resolved_complaints)

    waste_total = db.scalar(select(func.count(WasteCollection.id))) or 0
    waste_done = (
        db.scalar(
            select(func.count(WasteCollection.id)).where(WasteCollection.status == "completed")
        )
        or 0
    )
    waste_efficiency = round((waste_done / waste_total) * 100, 1) if waste_total > 0 else 0.0

    water_active = (
        db.scalar(
            select(func.count(WaterIssue.id)).where(
                WaterIssue.deleted_at.is_(None), WaterIssue.status != "resolved"
            )
        )
        or 0
    )
    roads_open = (
        db.scalar(
            select(func.count(RoadIssue.id)).where(
                RoadIssue.deleted_at.is_(None), RoadIssue.status != "repaired"
            )
        )
        or 0
    )

    # Category breakdown
    cat_rows = db.execute(
        select(ComplaintCategory.name, func.count(Complaint.id))
        .join(Complaint, Complaint.category_id == ComplaintCategory.id, isouter=True)
        .group_by(ComplaintCategory.name)
    ).all()
    by_category = [{"name": name, "count": int(cnt)} for name, cnt in cat_rows]

    # Department performance
    dept_rows = db.scalars(select(Department).where(Department.deleted_at.is_(None))).all()
    dept_perf = []
    for d in dept_rows:
        d_total = (
            db.scalar(
                select(func.count(Complaint.id)).where(
                    Complaint.department_id == d.id, Complaint.deleted_at.is_(None)
                )
            )
            or 0
        )
        d_res = (
            db.scalar(
                select(func.count(Complaint.id)).where(
                    Complaint.department_id == d.id,
                    Complaint.deleted_at.is_(None),
                    Complaint.status.in_(resolved_statuses),
                )
            )
            or 0
        )
        dept_perf.append(
            {
                "department": d.name,
                "total": d_total,
                "resolved": d_res,
                "rate": round((d_res / d_total) * 100, 1) if d_total > 0 else 0.0,
            }
        )

    # Priority breakdown
    prio_rows = db.execute(
        select(Complaint.priority, func.count(Complaint.id))
        .where(Complaint.deleted_at.is_(None))
        .group_by(Complaint.priority)
    ).all()
    by_priority = [{"priority": p, "count": int(c)} for p, c in prio_rows]

    return {
        "kpis": {
            "total_complaints": total_complaints,
            "resolved_complaints": resolved_complaints,
            "pending_complaints": pending_complaints,
            "resolution_rate": round((resolved_complaints / total_complaints) * 100, 1)
            if total_complaints > 0
            else 0.0,
            "waste_efficiency_percent": waste_efficiency,
            "active_water_issues": water_active,
            "open_road_issues": roads_open,
        },
        "by_category": by_category,
        "by_department": dept_perf,
        "by_priority": by_priority,
    }
