"""Pydantic schemas for Citizen profile and activity."""

from pydantic import BaseModel, Field


class CitizenProfileResponse(BaseModel):
    """Citizen profile details combined with user info."""

    user_id: int
    full_name: str
    email: str
    phone: str | None = None
    zone_id: int | None = None
    address_line: str | None = None
    ward_number: str | None = None
    postal_code: str | None = None
    notify_email: bool = True
    notify_in_app: bool = True
    notify_announcements: bool = True


class CitizenProfileUpdate(BaseModel):
    """Partial update payload for citizen profile & notification preferences."""

    full_name: str | None = Field(default=None, min_length=2, max_length=150)
    phone: str | None = Field(default=None, max_length=30)
    zone_id: int | None = None
    address_line: str | None = Field(default=None, max_length=255)
    ward_number: str | None = Field(default=None, max_length=30)
    postal_code: str | None = Field(default=None, max_length=20)
    notify_email: bool | None = None
    notify_in_app: bool | None = None
    notify_announcements: bool | None = None


class CitizenActivitySummary(BaseModel):
    """Personal complaint and activity summary for citizen dashboard."""

    total_complaints: int
    open_complaints: int
    resolved_complaints: int
    unread_notifications: int
