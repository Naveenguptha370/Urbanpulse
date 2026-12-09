"""Field Tasks and Inspection Reports REST API endpoints (/api/v1/tasks)."""

from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy import desc, func, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.auth import User
from app.models.department import Officer
from app.models.field_ops import FieldTask, InspectionReport
from app.permissions.rbac import MUNICIPAL_ROLES, SUPERVISOR_AND_ABOVE, require_roles

router = APIRouter(prefix="/tasks", tags=["Field Operations"])


class TaskCreate(BaseModel):
    department_id: int
    officer_id: int | None = None
    complaint_id: int | None = None
    title: str = Field(min_length=4, max_length=200)
    instructions: str | None = None
    priority: str = "medium"
    scheduled_for: datetime | None = None


class TaskUpdate(BaseModel):
    status: str | None = None
    officer_id: int | None = None
    scheduled_for: datetime | None = None


class InspectionCreate(BaseModel):
    findings: str = Field(min_length=5, max_length=2000)
    recommendation: str | None = None
    evidence_notes: str | None = None


class InspectionOut(BaseModel):
    id: int
    task_id: int
    officer_id: int | None = None
    findings: str
    recommendation: str | None = None
    evidence_notes: str | None = None
    created_at: datetime


class TaskOut(BaseModel):
    id: int
    task_code: str
    department_id: int
    department_name: str | None = None
    officer_id: int | None = None
    officer_name: str | None = None
    complaint_id: int | None = None
    title: str
    instructions: str | None = None
    priority: str
    status: str
    scheduled_for: datetime | None = None
    completed_at: datetime | None = None
    inspections: list[InspectionOut] = []
    created_at: datetime


def _to_out(t: FieldTask) -> TaskOut:
    return TaskOut(
        id=t.id,
        task_code=t.task_code,
        department_id=t.department_id,
        department_name=t.department.name if t.department else None,
        officer_id=t.officer_id,
        officer_name=t.officer.user.full_name if (t.officer and t.officer.user) else None,
        complaint_id=t.complaint_id,
        title=t.title,
        instructions=t.instructions,
        priority=t.priority,
        status=t.status,
        scheduled_for=t.scheduled_for,
        completed_at=t.completed_at,
        inspections=[
            InspectionOut(
                id=i.id,
                task_id=i.task_id,
                officer_id=i.officer_id,
                findings=i.findings,
                recommendation=i.recommendation,
                evidence_notes=i.evidence_notes,
                created_at=i.created_at,
            )
            for i in t.inspections
        ],
        created_at=t.created_at,
    )


@router.get("", response_model=list[TaskOut])
def list_tasks(
    status_filter: str | None = Query(default=None, alias="status"),
    department_id: int | None = Query(default=None),
    _: User = Depends(require_roles(*MUNICIPAL_ROLES)),
    db: Session = Depends(get_db),
) -> list[TaskOut]:
    """List field operation tasks."""
    q = select(FieldTask).order_by(desc(FieldTask.created_at))
    if status_filter:
        q = q.where(FieldTask.status == status_filter)
    if department_id:
        q = q.where(FieldTask.department_id == department_id)
    return [_to_out(t) for t in db.scalars(q.limit(100)).all()]


@router.post("", response_model=TaskOut, status_code=status.HTTP_201_CREATED)
def create_task(
    payload: TaskCreate,
    _: User = Depends(require_roles(*SUPERVISOR_AND_ABOVE)),
    db: Session = Depends(get_db),
) -> TaskOut:
    """Create and optionally assign a field operation task."""
    count = db.scalar(select(func.count(FieldTask.id))) or 0
    code = f"TSK-{datetime.now(UTC).year}-{count + 1:04d}"
    task = FieldTask(
        task_code=code,
        department_id=payload.department_id,
        officer_id=payload.officer_id,
        complaint_id=payload.complaint_id,
        title=payload.title.strip(),
        instructions=payload.instructions,
        priority=payload.priority,
        scheduled_for=payload.scheduled_for,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return _to_out(task)


@router.patch("/{task_id}", response_model=TaskOut)
def update_task(
    task_id: int,
    payload: TaskUpdate,
    _: User = Depends(require_roles(*MUNICIPAL_ROLES)),
    db: Session = Depends(get_db),
) -> TaskOut:
    """Update field task progress or assignment."""
    task = db.get(FieldTask, task_id)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found.")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(task, field, value)
    if payload.status == "completed" and task.completed_at is None:
        task.completed_at = datetime.now(UTC)
    db.commit()
    db.refresh(task)
    return _to_out(task)


@router.post(
    "/{task_id}/inspections",
    response_model=InspectionOut,
    status_code=status.HTTP_201_CREATED,
)
def submit_inspection(
    task_id: int,
    payload: InspectionCreate,
    actor: User = Depends(require_roles(*MUNICIPAL_ROLES)),
    db: Session = Depends(get_db),
) -> InspectionOut:
    """Submit a field inspection report for a task."""
    task = db.get(FieldTask, task_id)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found.")
    officer = db.scalar(select(Officer).where(Officer.user_id == actor.id))
    report = InspectionReport(
        task_id=task.id,
        officer_id=officer.id if officer else task.officer_id,
        findings=payload.findings.strip(),
        recommendation=payload.recommendation,
        evidence_notes=payload.evidence_notes,
    )
    db.add(report)
    db.commit()
    db.refresh(report)
    return InspectionOut(
        id=report.id,
        task_id=report.task_id,
        officer_id=report.officer_id,
        findings=report.findings,
        recommendation=report.recommendation,
        evidence_notes=report.evidence_notes,
        created_at=report.created_at,
    )
