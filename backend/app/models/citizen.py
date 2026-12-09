"""Citizen profile and preferences model."""

from sqlalchemy import Boolean, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.auth import User
from app.models.base import Base, TimestampMixin


class CitizenProfile(Base, TimestampMixin):
    """Extended profile, address, and notification preferences for citizens."""

    __tablename__ = "citizen_profiles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False, index=True
    )
    zone_id: Mapped[int | None] = mapped_column(
        ForeignKey("city_zones.id", ondelete="SET NULL"), nullable=True, index=True
    )
    address_line: Mapped[str | None] = mapped_column(String(255), nullable=True)
    ward_number: Mapped[str | None] = mapped_column(String(30), nullable=True)
    postal_code: Mapped[str | None] = mapped_column(String(20), nullable=True)
    notify_email: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    notify_in_app: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    notify_announcements: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    user: Mapped[User] = relationship()
