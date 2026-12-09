"""Department Management REST API endpoints (/api/v1/departments)."""

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.auth import User
from app.models.complaint import Complaint, ComplaintStatus
from app.models.department import Department, Officer
from app.permissions.rbac import ADMIN_ROLES, MUNICIPAL_ROLES, require_roles

router = APIRouter(prefix="/departments", tags=["Departments"])


class DepartmentCreate(BaseModel):
    code: str = Field(min_length=2, max_length=20)
    name: str = Field(min_length=3, max_length=120)
    description: str | None = None
    sla_hours: int = Field(default=48, ge=1, le=720)


class DepartmentOut(BaseModel):
    id: int
    code: str
    name: str
    description: str | None = None
    sla_hours: int
    is_active: bool
    officer_count: int = 0
    total_complaints: int = 0
    resolved_complaints: int = 0


def ensure_default_departments(db: Session) -> list[Department]:
    """Ensure the 6 canonical municipal departments exist."""
    defaults = [
        ("SAN", "Sanitation Department", "Solid waste collection and public sanitation", 24),
        ("WTR", "Water Supply Department", "Pipeline maintenance and water distribution", 24),
        ("RDS", "Road Maintenance Department", "Potholes, paving, and road infrastructure", 48),
        ("PHL", "Public Health Department", "Public hygiene and health inspections", 36),
        ("ELC", "Electrical Department", "Streetlights and municipal power lines", 24),
        ("GEN", "General Civic Services", "General municipal support and civic requests", 48),
    ]
    existing = {d.code: d for d in db.scalars(select(Department)).all()}
    created = False
    for code, name, desc, sla in defaults:
        if code not in existing:
            d = Department(code=code, name=name, description=desc, sla_hours=sla)
            db.add(d)
            existing[code] = d
            created = True
    if created:
        db.commit()
    return list(existing.values())


@router.get("", response_model=list[DepartmentOut])
def list_departments(
    _: User = Depends(require_roles(*MUNICIPAL_ROLES)),
    db: Session = Depends(get_db),
) -> list[DepartmentOut]:
    """List all departments with live officer & complaint counts."""
    depts = ensure_default_departments(db)
    result: list[DepartmentOut] = []
    for d in sorted(depts, key=lambda x: x.id):
        officer_cnt = (
            db.scalar(
                select(func.count(Officer.id)).where(
                    Officer.department_id == d.id, Officer.deleted_at.is_(None)
                )
            )
            or 0
        )
        total_c = (
            db.scalar(
                select(func.count(Complaint.id)).where(
                    Complaint.department_id == d.id, Complaint.deleted_at.is_(None)
                )
            )
            or 0
        )
        resolved_c = (
            db.scalar(
                select(func.count(Complaint.id)).where(
                    Complaint.department_id == d.id,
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
        result.append(
            DepartmentOut(
                id=d.id,
                code=d.code,
                name=d.name,
                description=d.description,
                sla_hours=d.sla_hours,
                is_active=d.is_active,
                officer_count=officer_cnt,
                total_complaints=total_c,
                resolved_complaints=resolved_c,
            )
        )
    return result


@router.post("", response_model=DepartmentOut, status_code=status.HTTP_201_CREATED)
def create_department(
    payload: DepartmentCreate,
    _: User = Depends(require_roles(*ADMIN_ROLES)),
    db: Session = Depends(get_db),
) -> DepartmentOut:
    """Create a new municipal department (Admin only)."""
    existing = db.scalar(select(Department).where(Department.code == payload.code.strip().upper()))
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Department code already exists."
        )
    dept = Department(
        code=payload.code.strip().upper(),
        name=payload.name.strip(),
        description=payload.description,
        sla_hours=payload.sla_hours,
    )
    db.add(dept)
    db.commit()
    db.refresh(dept)
    return DepartmentOut(
        id=dept.id,
        code=dept.code,
        name=dept.name,
        description=dept.description,
        sla_hours=dept.sla_hours,
        is_active=dept.is_active,
    )
