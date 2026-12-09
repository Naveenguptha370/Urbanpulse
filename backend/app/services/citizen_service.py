"""Citizen profile and activity service."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.auth import User
from app.models.citizen import CitizenProfile
from app.schemas.citizen import CitizenProfileResponse, CitizenProfileUpdate


def get_or_create_profile(db: Session, user: User) -> CitizenProfile:
    """Fetch citizen profile, creating a default record if missing."""
    profile = db.scalar(select(CitizenProfile).where(CitizenProfile.user_id == user.id))
    if profile is None:
        profile = CitizenProfile(user_id=user.id)
        db.add(profile)
        db.commit()
        db.refresh(profile)
    return profile


def format_profile(user: User, profile: CitizenProfile) -> CitizenProfileResponse:
    """Build combined CitizenProfileResponse."""
    return CitizenProfileResponse(
        user_id=user.id,
        full_name=user.full_name,
        email=user.email,
        phone=user.phone,
        zone_id=profile.zone_id,
        address_line=profile.address_line,
        ward_number=profile.ward_number,
        postal_code=profile.postal_code,
        notify_email=profile.notify_email,
        notify_in_app=profile.notify_in_app,
        notify_announcements=profile.notify_announcements,
    )


def update_citizen_profile(
    db: Session, user: User, payload: CitizenProfileUpdate
) -> CitizenProfileResponse:
    """Update user fields and citizen profile/preferences."""
    profile = get_or_create_profile(db, user)

    if payload.full_name is not None:
        user.full_name = payload.full_name.strip()
    if payload.phone is not None:
        user.phone = payload.phone.strip() or None

    for field in (
        "zone_id",
        "address_line",
        "ward_number",
        "postal_code",
        "notify_email",
        "notify_in_app",
        "notify_announcements",
    ):
        val = getattr(payload, field)
        if val is not None:
            setattr(profile, field, val)

    db.commit()
    db.refresh(user)
    db.refresh(profile)
    return format_profile(user, profile)
