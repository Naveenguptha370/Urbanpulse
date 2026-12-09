"""Pydantic schemas for Smart Complaint Management."""

from datetime import datetime

from pydantic import BaseModel, Field

from app.models.complaint import ComplaintPriority, ComplaintStatus


class ComplaintCategoryOut(BaseModel):
    """Complaint category item."""

    id: int
    slug: str
    name: str
    description: str | None = None
    default_department_id: int | None = None


class LocationInput(BaseModel):
    """Location payload when submitting a complaint."""

    zone_id: int | None = None
    address_line: str = Field(min_length=3, max_length=255)
    landmark: str | None = Field(default=None, max_length=150)
    postal_code: str | None = Field(default=None, max_length=20)
    latitude: float = Field(default=12.9716, ge=-90, le=90)
    longitude: float = Field(default=77.5946, ge=-180, le=180)


class LocationOut(BaseModel):
    """Location output."""

    id: int
    zone_id: int | None = None
    address_line: str
    landmark: str | None = None
    postal_code: str | None = None
    latitude: float
    longitude: float


class ComplaintCreate(BaseModel):
    """Payload to submit a new civic complaint."""

    category_id: int
    title: str = Field(min_length=5, max_length=200)
    description: str = Field(min_length=10, max_length=3000)
    priority: ComplaintPriority = ComplaintPriority.MEDIUM
    location: LocationInput


class ComplaintAssignRequest(BaseModel):
    """Assign complaint to department and optionally a field officer."""

    department_id: int
    officer_id: int | None = None
    notes: str | None = Field(default=None, max_length=1000)


class ComplaintStatusUpdate(BaseModel):
    """Transition complaint status with optional notes/reason."""

    status: ComplaintStatus
    notes: str | None = Field(default=None, max_length=1000)
    reason: str | None = Field(default=None, max_length=1000)


class FeedbackCreate(BaseModel):
    """Citizen feedback & rating on a resolved/verified/closed complaint."""

    rating: int = Field(ge=1, le=5)
    comment: str | None = Field(default=None, max_length=1000)


class StatusHistoryOut(BaseModel):
    """Immutable status transition entry."""

    id: int
    from_status: str | None = None
    to_status: str
    notes: str | None = None
    changed_by_id: int | None = None
    created_at: datetime


class AttachmentOut(BaseModel):
    """Attachment metadata."""

    id: int
    file_name: str
    file_path: str
    content_type: str
    file_size_bytes: int
    created_at: datetime


class FeedbackOut(BaseModel):
    """Citizen feedback output."""

    id: int
    rating: int
    comment: str | None = None
    created_at: datetime


class ComplaintOut(BaseModel):
    """Complaint detail/list item."""

    id: int
    complaint_code: str
    citizen_id: int
    citizen_name: str
    category_id: int
    category_name: str
    department_id: int | None = None
    department_name: str | None = None
    title: str
    description: str
    priority: str
    status: str
    rejection_reason: str | None = None
    reopen_reason: str | None = None
    location: LocationOut | None = None
    attachments: list[AttachmentOut] = []
    status_history: list[StatusHistoryOut] = []
    feedback: FeedbackOut | None = None
    created_at: datetime
    updated_at: datetime


class PaginatedComplaints(BaseModel):
    """Paginated complaint response."""

    items: list[ComplaintOut]
    total: int
    page: int
    page_size: int
