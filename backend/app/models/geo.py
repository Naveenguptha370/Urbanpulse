"""Geographical city zones and locations models."""

from sqlalchemy import Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class CityZone(Base, TimestampMixin):
    """Municipal administrative zone or ward."""

    __tablename__ = "city_zones"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(20), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    center_lat: Mapped[float] = mapped_column(Float, nullable=False, default=12.9716)
    center_lng: Mapped[float] = mapped_column(Float, nullable=False, default=77.5946)
    svg_path: Mapped[str | None] = mapped_column(Text, nullable=True)
    color_hex: Mapped[str] = mapped_column(String(20), nullable=False, default="#EFEAFF")

    locations: Mapped[list["Location"]] = relationship(back_populates="zone")


class Location(Base, TimestampMixin):
    """Specific street address / coordinate point within a city zone."""

    __tablename__ = "locations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    zone_id: Mapped[int | None] = mapped_column(
        ForeignKey("city_zones.id", ondelete="SET NULL"), nullable=True, index=True
    )
    address_line: Mapped[str] = mapped_column(String(255), nullable=False)
    landmark: Mapped[str | None] = mapped_column(String(150), nullable=True)
    postal_code: Mapped[str | None] = mapped_column(String(20), nullable=True)
    latitude: Mapped[float] = mapped_column(Float, nullable=False, index=True)
    longitude: Mapped[float] = mapped_column(Float, nullable=False, index=True)

    zone: Mapped[CityZone | None] = relationship(back_populates="locations")
