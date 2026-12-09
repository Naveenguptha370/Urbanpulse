"""Geographical City Intelligence REST API endpoints (/api/v1/locations)."""

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.auth import User
from app.models.civic_ops import RoadIssue, WaterIssue
from app.models.complaint import Complaint
from app.models.geo import CityZone
from app.permissions.rbac import get_current_user

router = APIRouter(prefix="/locations", tags=["Geographical Intelligence"])


class CityZoneOut(BaseModel):
    id: int
    code: str
    name: str
    description: str | None = None
    center_lat: float
    center_lng: float
    svg_path: str | None = None
    color_hex: str


class MapMarkerOut(BaseModel):
    id: str
    layer: str
    code: str
    title: str
    priority: str
    status: str
    latitude: float
    longitude: float
    address_line: str
    zone_id: int | None = None


def ensure_default_zones(db: Session) -> list[CityZone]:
    """Ensure 5 default self-contained SVG city zones exist."""
    defaults = [
        (
            "Z-NORTH", "North District", 12.995, 77.590,
            "M 40,30 L 240,30 L 240,160 L 40,160 Z", "#EFEAFF",
        ),
        (
            "Z-EAST", "East Tech Corridor", 12.975, 77.630,
            "M 250,30 L 460,30 L 460,180 L 250,180 Z", "#E8F5E9",
        ),
        (
            "Z-CENTRAL", "Central Civic Hub", 12.9716, 77.5946,
            "M 130,170 L 330,170 L 330,300 L 130,300 Z", "#EDE7F6",
        ),
        (
            "Z-WEST", "West Residential", 12.965, 77.550,
            "M 40,170 L 120,170 L 120,340 L 40,340 Z", "#FFF8E1",
        ),
        (
            "Z-SOUTH", "South Industrial", 12.935, 77.600,
            "M 130,310 L 460,310 L 460,420 L 130,420 Z", "#E3F2FD",
        ),
    ]
    existing = {z.code: z for z in db.scalars(select(CityZone)).all()}
    created = False
    for code, name, lat, lng, svg_path, color in defaults:
        if code not in existing:
            z = CityZone(
                code=code,
                name=name,
                center_lat=lat,
                center_lng=lng,
                svg_path=svg_path,
                color_hex=color,
            )
            db.add(z)
            existing[code] = z
            created = True
    if created:
        db.commit()
    return list(existing.values())


@router.get("/zones", response_model=list[CityZoneOut])
def list_zones(db: Session = Depends(get_db)) -> list[CityZoneOut]:
    """List city zones with self-contained SVG map geometry."""
    zones = ensure_default_zones(db)
    return [
        CityZoneOut(
            id=z.id,
            code=z.code,
            name=z.name,
            description=z.description,
            center_lat=z.center_lat,
            center_lng=z.center_lng,
            svg_path=z.svg_path,
            color_hex=z.color_hex,
        )
        for z in sorted(zones, key=lambda x: x.id)
    ]


@router.get("/markers", response_model=list[MapMarkerOut])
def list_map_markers(
    layer: str | None = Query(default=None),
    priority: str | None = Query(default=None),
    zone_id: int | None = Query(default=None),
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[MapMarkerOut]:
    """Return geo-markers across Complaints, Water, and Road layers."""
    markers: list[MapMarkerOut] = []

    if layer in (None, "complaints"):
        complaints = db.scalars(
            select(Complaint).where(Complaint.deleted_at.is_(None)).limit(100)
        ).all()
        for c in complaints:
            if c.location is None:
                continue
            if priority and c.priority != priority:
                continue
            if zone_id and c.location.zone_id != zone_id:
                continue
            markers.append(
                MapMarkerOut(
                    id=f"complaint-{c.id}",
                    layer="complaints",
                    code=c.complaint_code,
                    title=c.title,
                    priority=c.priority,
                    status=c.status,
                    latitude=c.location.latitude,
                    longitude=c.location.longitude,
                    address_line=c.location.address_line,
                    zone_id=c.location.zone_id,
                )
            )

    if layer in (None, "water"):
        water_issues = db.scalars(
            select(WaterIssue).where(WaterIssue.deleted_at.is_(None)).limit(100)
        ).all()
        for w in water_issues:
            if w.location is None:
                continue
            if priority and w.severity != priority:
                continue
            if zone_id and w.zone_id != zone_id:
                continue
            markers.append(
                MapMarkerOut(
                    id=f"water-{w.id}",
                    layer="water",
                    code=w.issue_code,
                    title=w.title,
                    priority=w.severity,
                    status=w.status,
                    latitude=w.location.latitude,
                    longitude=w.location.longitude,
                    address_line=w.location.address_line,
                    zone_id=w.zone_id,
                )
            )

    if layer in (None, "roads"):
        road_issues = db.scalars(
            select(RoadIssue).where(RoadIssue.deleted_at.is_(None)).limit(100)
        ).all()
        for r in road_issues:
            if r.location is None:
                continue
            if priority and r.severity != priority:
                continue
            if zone_id and r.zone_id != zone_id:
                continue
            markers.append(
                MapMarkerOut(
                    id=f"roads-{r.id}",
                    layer="roads",
                    code=r.issue_code,
                    title=r.title,
                    priority=r.severity,
                    status=r.status,
                    latitude=r.location.latitude,
                    longitude=r.location.longitude,
                    address_line=r.location.address_line,
                    zone_id=r.zone_id,
                )
            )

    return markers
