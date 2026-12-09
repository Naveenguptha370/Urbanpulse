"""Smart Complaint Management service and lifecycle state machine."""

from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException, UploadFile, status
from sqlalchemy import asc, desc, func, select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.auth import User
from app.models.complaint import (
    Complaint,
    ComplaintAssignment,
    ComplaintAttachment,
    ComplaintCategory,
    ComplaintStatus,
    ComplaintStatusHistory,
    Feedback,
)
from app.models.department import Department, Officer
from app.models.geo import Location
from app.permissions.rbac import RoleName
from app.schemas.complaint import (
    AttachmentOut,
    ComplaintAssignRequest,
    ComplaintCategoryOut,
    ComplaintCreate,
    ComplaintOut,
    ComplaintStatusUpdate,
    FeedbackCreate,
    FeedbackOut,
    LocationOut,
    PaginatedComplaints,
    StatusHistoryOut,
)

settings = get_settings()

ALLOWED_TRANSITIONS: dict[str, set[str]] = {
    ComplaintStatus.SUBMITTED.value: {
        ComplaintStatus.UNDER_REVIEW.value,
        ComplaintStatus.ASSIGNED.value,
        ComplaintStatus.REJECTED.value,
    },
    ComplaintStatus.UNDER_REVIEW.value: {
        ComplaintStatus.ASSIGNED.value,
        ComplaintStatus.REJECTED.value,
    },
    ComplaintStatus.ASSIGNED.value: {
        ComplaintStatus.IN_PROGRESS.value,
        ComplaintStatus.REJECTED.value,
    },
    ComplaintStatus.IN_PROGRESS.value: {
        ComplaintStatus.RESOLVED.value,
        ComplaintStatus.ASSIGNED.value,
    },
    ComplaintStatus.RESOLVED.value: {
        ComplaintStatus.VERIFIED.value,
        ComplaintStatus.REOPENED.value,
    },
    ComplaintStatus.VERIFIED.value: {
        ComplaintStatus.CLOSED.value,
        ComplaintStatus.REOPENED.value,
    },
    ComplaintStatus.CLOSED.value: {
        ComplaintStatus.REOPENED.value,
    },
    ComplaintStatus.REOPENED.value: {
        ComplaintStatus.UNDER_REVIEW.value,
        ComplaintStatus.ASSIGNED.value,
        ComplaintStatus.IN_PROGRESS.value,
    },
    ComplaintStatus.REJECTED.value: {
        ComplaintStatus.REOPENED.value,
    },
}

ALLOWED_UPLOAD_MIME_TYPES = {"image/jpeg", "image/png", "image/webp"}


def ensure_default_categories(db: Session) -> list[ComplaintCategory]:
    """Ensure the 8 canonical civic complaint categories exist."""
    defaults = [
        ("garbage-accumulation", "Garbage Accumulation"),
        ("road-damage", "Road Damage"),
        ("water-leakage", "Water Leakage"),
        ("drainage-problems", "Drainage Problems"),
        ("streetlight-problems", "Streetlight Problems"),
        ("illegal-dumping", "Illegal Dumping"),
        ("public-sanitation", "Public Sanitation"),
        ("other-civic-issues", "Other Civic Issues"),
    ]
    existing = {c.slug: c for c in db.scalars(select(ComplaintCategory)).all()}
    created = False
    for slug, name in defaults:
        if slug not in existing:
            cat = ComplaintCategory(slug=slug, name=name)
            db.add(cat)
            existing[slug] = cat
            created = True
    if created:
        db.commit()
    return list(existing.values())


def to_complaint_out(c: Complaint) -> ComplaintOut:
    """Serialize Complaint ORM entity to ComplaintOut schema."""
    return ComplaintOut(
        id=c.id,
        complaint_code=c.complaint_code,
        citizen_id=c.citizen_id,
        citizen_name=c.citizen.full_name if c.citizen else "Citizen",
        category_id=c.category_id,
        category_name=c.category.name if c.category else "General",
        department_id=c.department_id,
        department_name=c.department.name if c.department else None,
        title=c.title,
        description=c.description,
        priority=c.priority,
        status=c.status,
        rejection_reason=c.rejection_reason,
        reopen_reason=c.reopen_reason,
        location=(
            LocationOut(
                id=c.location.id,
                zone_id=c.location.zone_id,
                address_line=c.location.address_line,
                landmark=c.location.landmark,
                postal_code=c.location.postal_code,
                latitude=c.location.latitude,
                longitude=c.location.longitude,
            )
            if c.location
            else None
        ),
        attachments=[
            AttachmentOut(
                id=a.id,
                file_name=a.file_name,
                file_path=a.file_path,
                content_type=a.content_type,
                file_size_bytes=a.file_size_bytes,
                created_at=a.created_at,
            )
            for a in c.attachments
        ],
        status_history=[
            StatusHistoryOut(
                id=h.id,
                from_status=h.from_status,
                to_status=h.to_status,
                notes=h.notes,
                changed_by_id=h.changed_by_id,
                created_at=h.created_at,
            )
            for h in c.status_history
        ],
        feedback=(
            FeedbackOut(
                id=c.feedback.id,
                rating=c.feedback.rating,
                comment=c.feedback.comment,
                created_at=c.feedback.created_at,
            )
            if c.feedback
            else None
        ),
        created_at=c.created_at,
        updated_at=c.updated_at,
    )


def list_categories(db: Session) -> list[ComplaintCategoryOut]:
    """List all complaint categories, seeding defaults if empty."""
    cats = ensure_default_categories(db)
    return [
        ComplaintCategoryOut(
            id=c.id,
            slug=c.slug,
            name=c.name,
            description=c.description,
            default_department_id=c.default_department_id,
        )
        for c in sorted(cats, key=lambda x: x.id)
    ]


def create_complaint(db: Session, citizen: User, payload: ComplaintCreate) -> ComplaintOut:
    """Create a new complaint and initial status history entry."""
    category = db.get(ComplaintCategory, payload.category_id)
    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Complaint category not found."
        )

    loc = Location(
        zone_id=payload.location.zone_id,
        address_line=payload.location.address_line.strip(),
        landmark=payload.location.landmark,
        postal_code=payload.location.postal_code,
        latitude=payload.location.latitude,
        longitude=payload.location.longitude,
    )
    db.add(loc)
    db.flush()

    year = datetime.now(UTC).year
    count = db.scalar(select(func.count(Complaint.id))) or 0
    code = f"UP-{year}-{count + 1:05d}"

    complaint = Complaint(
        complaint_code=code,
        citizen_id=citizen.id,
        category_id=category.id,
        department_id=category.default_department_id,
        location_id=loc.id,
        title=payload.title.strip(),
        description=payload.description.strip(),
        priority=payload.priority.value,
        status=ComplaintStatus.SUBMITTED.value,
    )
    db.add(complaint)
    db.flush()

    db.add(
        ComplaintStatusHistory(
            complaint_id=complaint.id,
            changed_by_id=citizen.id,
            from_status=None,
            to_status=ComplaintStatus.SUBMITTED.value,
            notes="Complaint submitted by citizen.",
        )
    )
    db.commit()
    db.refresh(complaint)
    return to_complaint_out(complaint)


def list_complaints(
    db: Session,
    current_user: User,
    page: int = 1,
    page_size: int = 10,
    status_filter: str | None = None,
    priority_filter: str | None = None,
    category_id: int | None = None,
    search: str | None = None,
    sort_by: str = "created_at",
    sort_order: str = "desc",
) -> PaginatedComplaints:
    """List complaints scoped by user role with pagination, filtering, and sorting."""
    query = select(Complaint).where(Complaint.deleted_at.is_(None))
    roles = set(current_user.role_names)

    # Citizens only see their own complaints
    if roles == {RoleName.CITIZEN.value}:
        query = query.where(Complaint.citizen_id == current_user.id)

    if status_filter:
        query = query.where(Complaint.status == status_filter)
    if priority_filter:
        query = query.where(Complaint.priority == priority_filter)
    if category_id:
        query = query.where(Complaint.category_id == category_id)
    if search:
        pattern = f"%{search.strip()}%"
        query = query.where(
            Complaint.title.ilike(pattern) | Complaint.complaint_code.ilike(pattern)
        )

    total = db.scalar(select(func.count()).select_from(query.subquery())) or 0

    sort_col = {
        "created_at": Complaint.created_at,
        "priority": Complaint.priority,
        "status": Complaint.status,
        "complaint_code": Complaint.complaint_code,
    }.get(sort_by, Complaint.created_at)

    order_expr = asc(sort_col) if sort_order == "asc" else desc(sort_col)
    items = db.scalars(
        query.order_by(order_expr).offset((page - 1) * page_size).limit(page_size)
    ).all()

    return PaginatedComplaints(
        items=[to_complaint_out(c) for c in items],
        total=total,
        page=page,
        page_size=page_size,
    )


def get_complaint_for_user(db: Session, complaint_id: int, current_user: User) -> Complaint:
    """Fetch a single complaint enforcing citizen ownership or municipal role."""
    complaint = db.scalar(
        select(Complaint).where(Complaint.id == complaint_id, Complaint.deleted_at.is_(None))
    )
    if complaint is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Complaint not found.")

    roles = set(current_user.role_names)
    if roles == {RoleName.CITIZEN.value} and complaint.citizen_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only view your own complaints.",
        )
    return complaint


def assign_complaint(
    db: Session, complaint_id: int, actor: User, payload: ComplaintAssignRequest
) -> ComplaintOut:
    """Assign complaint to department and optional field officer."""
    complaint = get_complaint_for_user(db, complaint_id, actor)
    dept = db.get(Department, payload.department_id)
    if dept is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Department not found.")

    if payload.officer_id is not None:
        officer = db.get(Officer, payload.officer_id)
        if officer is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Officer not found.")

    complaint.department_id = dept.id
    prev_status = complaint.status
    if prev_status in (
        ComplaintStatus.SUBMITTED.value,
        ComplaintStatus.UNDER_REVIEW.value,
        ComplaintStatus.REOPENED.value,
    ):
        complaint.status = ComplaintStatus.ASSIGNED.value
        db.add(
            ComplaintStatusHistory(
                complaint_id=complaint.id,
                changed_by_id=actor.id,
                from_status=prev_status,
                to_status=ComplaintStatus.ASSIGNED.value,
                notes=payload.notes or f"Assigned to {dept.name}.",
            )
        )

    db.add(
        ComplaintAssignment(
            complaint_id=complaint.id,
            department_id=dept.id,
            officer_id=payload.officer_id,
            assigned_by_id=actor.id,
            notes=payload.notes,
        )
    )
    db.commit()
    db.refresh(complaint)
    return to_complaint_out(complaint)


def transition_complaint_status(
    db: Session, complaint_id: int, actor: User, payload: ComplaintStatusUpdate
) -> ComplaintOut:
    """Validate and apply a complaint lifecycle status transition."""
    complaint = get_complaint_for_user(db, complaint_id, actor)
    target = payload.status.value
    current = complaint.status

    allowed = ALLOWED_TRANSITIONS.get(current, set())
    if target not in allowed:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid status transition from '{current}' to '{target}'.",
        )

    if target == ComplaintStatus.REJECTED.value:
        if not payload.reason or len(payload.reason.strip()) < 5:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="A rejection reason of at least 5 characters is required.",
            )
        complaint.rejection_reason = payload.reason.strip()

    if target == ComplaintStatus.REOPENED.value:
        if not payload.reason or len(payload.reason.strip()) < 5:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="A reopen reason of at least 5 characters is required.",
            )
        complaint.reopen_reason = payload.reason.strip()

    complaint.status = target
    db.add(
        ComplaintStatusHistory(
            complaint_id=complaint.id,
            changed_by_id=actor.id,
            from_status=current,
            to_status=target,
            notes=payload.notes or payload.reason,
        )
    )
    db.commit()
    db.refresh(complaint)
    return to_complaint_out(complaint)


async def add_attachment(
    db: Session, complaint_id: int, actor: User, file: UploadFile
) -> AttachmentOut:
    """Validate and store a complaint image attachment locally."""
    complaint = get_complaint_for_user(db, complaint_id, actor)

    if file.content_type not in ALLOWED_UPLOAD_MIME_TYPES:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Only JPEG, PNG, and WEBP images are permitted.",
        )

    content = await file.read()
    max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    if len(content) > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File size exceeds {settings.MAX_UPLOAD_SIZE_MB}MB limit.",
        )

    upload_root = Path(settings.UPLOAD_DIR) / "complaints" / str(complaint.id)
    upload_root.mkdir(parents=True, exist_ok=True)
    safe_ext = Path(file.filename or "image.png").suffix.lower() or ".png"
    stored_name = f"{uuid4().hex}{safe_ext}"
    stored_path = upload_root / stored_name
    stored_path.write_bytes(content)

    attachment = ComplaintAttachment(
        complaint_id=complaint.id,
        uploaded_by_id=actor.id,
        file_name=Path(file.filename or stored_name).name,
        file_path=str(stored_path).replace("\\", "/"),
        content_type=file.content_type,
        file_size_bytes=len(content),
    )
    db.add(attachment)
    db.commit()
    db.refresh(attachment)
    return AttachmentOut(
        id=attachment.id,
        file_name=attachment.file_name,
        file_path=attachment.file_path,
        content_type=attachment.content_type,
        file_size_bytes=attachment.file_size_bytes,
        created_at=attachment.created_at,
    )


def submit_feedback(
    db: Session, complaint_id: int, citizen: User, payload: FeedbackCreate
) -> FeedbackOut:
    """Allow complaint owner to submit rating & comment once resolved/verified/closed."""
    complaint = get_complaint_for_user(db, complaint_id, citizen)
    if complaint.citizen_id != citizen.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the reporting citizen can submit feedback.",
        )
    if complaint.status not in (
        ComplaintStatus.RESOLVED.value,
        ComplaintStatus.VERIFIED.value,
        ComplaintStatus.CLOSED.value,
    ):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Feedback can only be submitted after complaint resolution.",
        )
    if complaint.feedback is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Feedback has already been submitted for this complaint.",
        )

    fb = Feedback(
        complaint_id=complaint.id,
        citizen_id=citizen.id,
        rating=payload.rating,
        comment=payload.comment.strip() if payload.comment else None,
    )
    db.add(fb)
    db.commit()
    db.refresh(fb)
    return FeedbackOut(id=fb.id, rating=fb.rating, comment=fb.comment, created_at=fb.created_at)
