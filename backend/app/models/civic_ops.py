"""Civic infrastructure models: Waste Management, Water Management, and Road Infrastructure."""

from datetime import date, datetime

from sqlalchemy import Date, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, SoftDeleteMixin, TimestampMixin
from app.models.department import Department, Officer
from app.models.geo import CityZone, Location


class WasteVehicle(Base, TimestampMixin, SoftDeleteMixin):
    """Municipal waste collection vehicle."""

    __tablename__ = "waste_vehicles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    registration_number: Mapped[str] = mapped_column(
        String(40), unique=True, nullable=False, index=True
    )
    vehicle_type: Mapped[str] = mapped_column(String(60), nullable=False)
    capacity_tons: Mapped[float] = mapped_column(Float, nullable=False, default=5.0)
    driver_name: Mapped[str] = mapped_column(String(120), nullable=False)
    zone_id: Mapped[int | None] = mapped_column(
        ForeignKey("city_zones.id", ondelete="SET NULL"), nullable=True, index=True
    )
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="active")

    zone: Mapped[CityZone | None] = relationship(lazy="selectin")


class WasteCollection(Base, TimestampMixin):
    """Scheduled or reported waste collection record."""

    __tablename__ = "waste_collections"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    zone_id: Mapped[int | None] = mapped_column(
        ForeignKey("city_zones.id", ondelete="SET NULL"), nullable=True, index=True
    )
    vehicle_id: Mapped[int | None] = mapped_column(
        ForeignKey("waste_vehicles.id", ondelete="SET NULL"), nullable=True, index=True
    )
    waste_category: Mapped[str] = mapped_column(String(50), nullable=False)
    scheduled_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    status: Mapped[str] = mapped_column(
        String(30), nullable=False, default="scheduled", index=True
    )
    collected_tons: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    missed_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    zone: Mapped[CityZone | None] = relationship(lazy="selectin")
    vehicle: Mapped[WasteVehicle | None] = relationship(lazy="selectin")


class WaterIssue(Base, TimestampMixin, SoftDeleteMixin):
    """Water leakage, pipeline issue, or supply complaint."""

    __tablename__ = "water_issues"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    issue_code: Mapped[str] = mapped_column(String(30), unique=True, nullable=False, index=True)
    zone_id: Mapped[int | None] = mapped_column(
        ForeignKey("city_zones.id", ondelete="SET NULL"), nullable=True, index=True
    )
    location_id: Mapped[int | None] = mapped_column(
        ForeignKey("locations.id", ondelete="SET NULL"), nullable=True
    )
    department_id: Mapped[int | None] = mapped_column(
        ForeignKey("departments.id", ondelete="SET NULL"), nullable=True
    )
    assigned_officer_id: Mapped[int | None] = mapped_column(
        ForeignKey("officers.id", ondelete="SET NULL"), nullable=True
    )
    issue_type: Mapped[str] = mapped_column(String(60), nullable=False, index=True)
    severity: Mapped[str] = mapped_column(String(20), nullable=False, default="medium", index=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="reported", index=True)
    scheduled_maintenance_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    zone: Mapped[CityZone | None] = relationship(lazy="selectin")
    location: Mapped[Location | None] = relationship(lazy="selectin")
    department: Mapped[Department | None] = relationship(lazy="selectin")
    assigned_officer: Mapped[Officer | None] = relationship(lazy="selectin")


class RoadIssue(Base, TimestampMixin, SoftDeleteMixin):
    """Road damage, pothole, or infrastructure maintenance request."""

    __tablename__ = "road_issues"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    issue_code: Mapped[str] = mapped_column(String(30), unique=True, nullable=False, index=True)
    zone_id: Mapped[int | None] = mapped_column(
        ForeignKey("city_zones.id", ondelete="SET NULL"), nullable=True, index=True
    )
    location_id: Mapped[int | None] = mapped_column(
        ForeignKey("locations.id", ondelete="SET NULL"), nullable=True
    )
    department_id: Mapped[int | None] = mapped_column(
        ForeignKey("departments.id", ondelete="SET NULL"), nullable=True
    )
    assigned_officer_id: Mapped[int | None] = mapped_column(
        ForeignKey("officers.id", ondelete="SET NULL"), nullable=True
    )
    issue_type: Mapped[str] = mapped_column(String(60), nullable=False, index=True)
    severity: Mapped[str] = mapped_column(String(20), nullable=False, default="medium", index=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="reported", index=True)
    inspection_notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    zone: Mapped[CityZone | None] = relationship(lazy="selectin")
    location: Mapped[Location | None] = relationship(lazy="selectin")
    department: Mapped[Department | None] = relationship(lazy="selectin")
    assigned_officer: Mapped[Officer | None] = relationship(lazy="selectin")
