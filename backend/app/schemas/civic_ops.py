"""Pydantic schemas for Waste, Water, and Road Infrastructure modules."""

from datetime import date, datetime

from pydantic import BaseModel, Field


# --- Waste ---
class WasteVehicleCreate(BaseModel):
    registration_number: str = Field(min_length=3, max_length=40)
    vehicle_type: str = Field(min_length=2, max_length=60)
    capacity_tons: float = Field(default=5.0, gt=0)
    driver_name: str = Field(min_length=2, max_length=120)
    zone_id: int | None = None
    status: str = "active"


class WasteVehicleOut(BaseModel):
    id: int
    registration_number: str
    vehicle_type: str
    capacity_tons: float
    driver_name: str
    zone_id: int | None = None
    zone_name: str | None = None
    status: str


class WasteCollectionCreate(BaseModel):
    zone_id: int | None = None
    vehicle_id: int | None = None
    waste_category: str = Field(min_length=2, max_length=50)
    scheduled_date: date
    status: str = "scheduled"
    collected_tons: float = Field(default=0.0, ge=0)
    missed_reason: str | None = None
    notes: str | None = None


class WasteCollectionUpdate(BaseModel):
    status: str | None = None
    collected_tons: float | None = Field(default=None, ge=0)
    missed_reason: str | None = None
    notes: str | None = None


class WasteCollectionOut(BaseModel):
    id: int
    zone_id: int | None = None
    zone_name: str | None = None
    vehicle_id: int | None = None
    vehicle_reg: str | None = None
    waste_category: str
    scheduled_date: date
    status: str
    collected_tons: float
    missed_reason: str | None = None
    notes: str | None = None


class WasteStatsOut(BaseModel):
    total_collections: int
    completed_collections: int
    missed_collections: int
    efficiency_percent: float
    total_tons_collected: float
    by_category: list[dict[str, float | int | str]]


# --- Water ---
class WaterIssueCreate(BaseModel):
    zone_id: int | None = None
    address_line: str = Field(min_length=3, max_length=255)
    latitude: float = 12.9716
    longitude: float = 77.5946
    issue_type: str = Field(min_length=2, max_length=60)
    severity: str = "medium"
    title: str = Field(min_length=4, max_length=200)
    description: str = Field(min_length=5, max_length=2000)
    scheduled_maintenance_at: datetime | None = None


class WaterIssueUpdate(BaseModel):
    status: str | None = None
    severity: str | None = None
    assigned_officer_id: int | None = None
    scheduled_maintenance_at: datetime | None = None


class WaterIssueOut(BaseModel):
    id: int
    issue_code: str
    zone_id: int | None = None
    zone_name: str | None = None
    address_line: str | None = None
    issue_type: str
    severity: str
    title: str
    description: str
    status: str
    assigned_officer_id: int | None = None
    scheduled_maintenance_at: datetime | None = None
    created_at: datetime


# --- Roads ---
class RoadIssueCreate(BaseModel):
    zone_id: int | None = None
    address_line: str = Field(min_length=3, max_length=255)
    latitude: float = 12.9716
    longitude: float = 77.5946
    issue_type: str = Field(min_length=2, max_length=60)
    severity: str = "medium"
    title: str = Field(min_length=4, max_length=200)
    description: str = Field(min_length=5, max_length=2000)


class RoadIssueUpdate(BaseModel):
    status: str | None = None
    severity: str | None = None
    assigned_officer_id: int | None = None
    inspection_notes: str | None = None


class RoadIssueOut(BaseModel):
    id: int
    issue_code: str
    zone_id: int | None = None
    zone_name: str | None = None
    address_line: str | None = None
    issue_type: str
    severity: str
    title: str
    description: str
    status: str
    assigned_officer_id: int | None = None
    inspection_notes: str | None = None
    created_at: datetime
