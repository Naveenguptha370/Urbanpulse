"""Smart Complaint Management REST API endpoints."""

from fastapi import APIRouter, Depends, File, Query, UploadFile, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.auth import User
from app.permissions.rbac import (
    MUNICIPAL_ROLES,
    SUPERVISOR_AND_ABOVE,
    get_current_user,
    require_roles,
)
from app.schemas.complaint import (
    AttachmentOut,
    ComplaintAssignRequest,
    ComplaintCategoryOut,
    ComplaintCreate,
    ComplaintOut,
    ComplaintStatusUpdate,
    FeedbackCreate,
    FeedbackOut,
    PaginatedComplaints,
)
from app.services.complaint_service import (
    add_attachment,
    assign_complaint,
    create_complaint,
    get_complaint_for_user,
    list_categories,
    list_complaints,
    submit_feedback,
    to_complaint_out,
    transition_complaint_status,
)

router = APIRouter(prefix="/complaints", tags=["Complaints"])


@router.get("/categories", response_model=list[ComplaintCategoryOut])
def get_categories(db: Session = Depends(get_db)) -> list[ComplaintCategoryOut]:
    """List all civic complaint categories."""
    return list_categories(db)


@router.post("", response_model=ComplaintOut, status_code=status.HTTP_201_CREATED)
def submit_complaint(
    payload: ComplaintCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ComplaintOut:
    """Submit a new civic complaint."""
    return create_complaint(db, current_user, payload)


@router.get("", response_model=PaginatedComplaints)
def get_complaints(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    status_filter: str | None = Query(default=None, alias="status"),
    priority: str | None = Query(default=None),
    category_id: int | None = Query(default=None),
    search: str | None = Query(default=None),
    sort_by: str = Query(default="created_at"),
    sort_order: str = Query(default="desc", pattern="^(asc|desc)$"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PaginatedComplaints:
    """List complaints with pagination, filtering, and sorting."""
    return list_complaints(
        db=db,
        current_user=current_user,
        page=page,
        page_size=page_size,
        status_filter=status_filter,
        priority_filter=priority,
        category_id=category_id,
        search=search,
        sort_by=sort_by,
        sort_order=sort_order,
    )


@router.get("/{complaint_id}", response_model=ComplaintOut)
def get_complaint(
    complaint_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ComplaintOut:
    """Retrieve complaint details and full status history."""
    complaint = get_complaint_for_user(db, complaint_id, current_user)
    return to_complaint_out(complaint)


@router.post("/{complaint_id}/assign", response_model=ComplaintOut)
def assign(
    complaint_id: int,
    payload: ComplaintAssignRequest,
    actor: User = Depends(require_roles(*SUPERVISOR_AND_ABOVE)),
    db: Session = Depends(get_db),
) -> ComplaintOut:
    """Assign complaint to a department and field officer (Supervisor/Admin)."""
    return assign_complaint(db, complaint_id, actor, payload)


@router.post("/{complaint_id}/status", response_model=ComplaintOut)
def update_status(
    complaint_id: int,
    payload: ComplaintStatusUpdate,
    actor: User = Depends(require_roles(*MUNICIPAL_ROLES)),
    db: Session = Depends(get_db),
) -> ComplaintOut:
    """Transition complaint lifecycle status (Municipal staff)."""
    return transition_complaint_status(db, complaint_id, actor, payload)


@router.post(
    "/{complaint_id}/attachments",
    response_model=AttachmentOut,
    status_code=status.HTTP_201_CREATED,
)
async def upload_attachment(
    complaint_id: int,
    file: UploadFile = File(...),
    actor: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AttachmentOut:
    """Upload image attachment for a complaint."""
    return await add_attachment(db, complaint_id, actor, file)


@router.post(
    "/{complaint_id}/feedback",
    response_model=FeedbackOut,
    status_code=status.HTTP_201_CREATED,
)
def post_feedback(
    complaint_id: int,
    payload: FeedbackCreate,
    citizen: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> FeedbackOut:
    """Submit citizen rating and feedback for a resolved complaint."""
    return submit_feedback(db, complaint_id, citizen, payload)
