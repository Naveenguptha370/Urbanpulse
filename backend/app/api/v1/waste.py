"""Waste Management REST API endpoints (/api/v1/waste)."""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import desc, func, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.auth import User
from app.models.civic_ops import WasteCollection, WasteVehicle
from app.permissions.rbac import MUNICIPAL_ROLES, SUPERVISOR_AND_ABOVE, require_roles
from app.schemas.civic_ops import (
    WasteCollectionCreate,
    WasteCollectionOut,
    WasteCollectionUpdate,
    WasteStatsOut,
    WasteVehicleCreate,
    WasteVehicleOut,
)

router = APIRouter(prefix="/waste", tags=["Waste Management"])


@router.get("/vehicles", response_model=list[WasteVehicleOut])
def list_vehicles(
    _: User = Depends(require_roles(*MUNICIPAL_ROLES)),
    db: Session = Depends(get_db),
) -> list[WasteVehicleOut]:
    """List all active waste collection vehicles."""
    vehicles = db.scalars(
        select(WasteVehicle).where(WasteVehicle.deleted_at.is_(None)).order_by(WasteVehicle.id)
    ).all()
    return [
        WasteVehicleOut(
            id=v.id,
            registration_number=v.registration_number,
            vehicle_type=v.vehicle_type,
            capacity_tons=v.capacity_tons,
            driver_name=v.driver_name,
            zone_id=v.zone_id,
            zone_name=v.zone.name if v.zone else None,
            status=v.status,
        )
        for v in vehicles
    ]


@router.post("/vehicles", response_model=WasteVehicleOut, status_code=status.HTTP_201_CREATED)
def create_vehicle(
    payload: WasteVehicleCreate,
    _: User = Depends(require_roles(*SUPERVISOR_AND_ABOVE)),
    db: Session = Depends(get_db),
) -> WasteVehicleOut:
    """Register a waste collection vehicle."""
    existing = db.scalar(
        select(WasteVehicle).where(
            WasteVehicle.registration_number == payload.registration_number.strip().upper()
        )
    )
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Vehicle registration number already exists.",
        )
    v = WasteVehicle(
        registration_number=payload.registration_number.strip().upper(),
        vehicle_type=payload.vehicle_type.strip(),
        capacity_tons=payload.capacity_tons,
        driver_name=payload.driver_name.strip(),
        zone_id=payload.zone_id,
        status=payload.status,
    )
    db.add(v)
    db.commit()
    db.refresh(v)
    return WasteVehicleOut(
        id=v.id,
        registration_number=v.registration_number,
        vehicle_type=v.vehicle_type,
        capacity_tons=v.capacity_tons,
        driver_name=v.driver_name,
        zone_id=v.zone_id,
        zone_name=v.zone.name if v.zone else None,
        status=v.status,
    )


@router.get("/collections", response_model=list[WasteCollectionOut])
def list_collections(
    status_filter: str | None = Query(default=None, alias="status"),
    zone_id: int | None = Query(default=None),
    _: User = Depends(require_roles(*MUNICIPAL_ROLES)),
    db: Session = Depends(get_db),
) -> list[WasteCollectionOut]:
    """List waste collection schedules and missed reports."""
    q = select(WasteCollection).order_by(
        desc(WasteCollection.scheduled_date), desc(WasteCollection.id)
    )
    if status_filter:
        q = q.where(WasteCollection.status == status_filter)
    if zone_id:
        q = q.where(WasteCollection.zone_id == zone_id)
    rows = db.scalars(q.limit(100)).all()
    return [
        WasteCollectionOut(
            id=r.id,
            zone_id=r.zone_id,
            zone_name=r.zone.name if r.zone else None,
            vehicle_id=r.vehicle_id,
            vehicle_reg=r.vehicle.registration_number if r.vehicle else None,
            waste_category=r.waste_category,
            scheduled_date=r.scheduled_date,
            status=r.status,
            collected_tons=r.collected_tons,
            missed_reason=r.missed_reason,
            notes=r.notes,
        )
        for r in rows
    ]


@router.post("/collections", response_model=WasteCollectionOut, status_code=status.HTTP_201_CREATED)
def create_collection(
    payload: WasteCollectionCreate,
    _: User = Depends(require_roles(*MUNICIPAL_ROLES)),
    db: Session = Depends(get_db),
) -> WasteCollectionOut:
    """Schedule a waste collection or log a missed collection."""
    row = WasteCollection(**payload.model_dump())
    db.add(row)
    db.commit()
    db.refresh(row)
    return WasteCollectionOut(
        id=row.id,
        zone_id=row.zone_id,
        zone_name=row.zone.name if row.zone else None,
        vehicle_id=row.vehicle_id,
        vehicle_reg=row.vehicle.registration_number if row.vehicle else None,
        waste_category=row.waste_category,
        scheduled_date=row.scheduled_date,
        status=row.status,
        collected_tons=row.collected_tons,
        missed_reason=row.missed_reason,
        notes=row.notes,
    )


@router.patch("/collections/{collection_id}", response_model=WasteCollectionOut)
def update_collection(
    collection_id: int,
    payload: WasteCollectionUpdate,
    _: User = Depends(require_roles(*MUNICIPAL_ROLES)),
    db: Session = Depends(get_db),
) -> WasteCollectionOut:
    """Update waste collection status, tonnage, or resolution notes."""
    row = db.get(WasteCollection, collection_id)
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Collection not found.")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(row, field, value)
    db.commit()
    db.refresh(row)
    return WasteCollectionOut(
        id=row.id,
        zone_id=row.zone_id,
        zone_name=row.zone.name if row.zone else None,
        vehicle_id=row.vehicle_id,
        vehicle_reg=row.vehicle.registration_number if row.vehicle else None,
        waste_category=row.waste_category,
        scheduled_date=row.scheduled_date,
        status=row.status,
        collected_tons=row.collected_tons,
        missed_reason=row.missed_reason,
        notes=row.notes,
    )


@router.get("/stats", response_model=WasteStatsOut)
def get_waste_stats(
    _: User = Depends(require_roles(*MUNICIPAL_ROLES)),
    db: Session = Depends(get_db),
) -> WasteStatsOut:
    """Return database-derived waste collection statistics."""
    total = db.scalar(select(func.count(WasteCollection.id))) or 0
    completed = (
        db.scalar(
            select(func.count(WasteCollection.id)).where(WasteCollection.status == "completed")
        )
        or 0
    )
    missed = (
        db.scalar(select(func.count(WasteCollection.id)).where(WasteCollection.status == "missed"))
        or 0
    )
    tons = db.scalar(select(func.coalesce(func.sum(WasteCollection.collected_tons), 0.0))) or 0.0
    efficiency = round((completed / total) * 100, 1) if total > 0 else 0.0

    cat_rows = db.execute(
        select(
            WasteCollection.waste_category,
            func.count(WasteCollection.id),
            func.coalesce(func.sum(WasteCollection.collected_tons), 0.0),
        ).group_by(WasteCollection.waste_category)
    ).all()

    return WasteStatsOut(
        total_collections=total,
        completed_collections=completed,
        missed_collections=missed,
        efficiency_percent=efficiency,
        total_tons_collected=round(float(tons), 2),
        by_category=[
            {"category": cat, "count": int(cnt), "tons": round(float(t), 2)}
            for cat, cnt, t in cat_rows
        ],
    )
