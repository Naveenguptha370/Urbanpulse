"""Idempotent demonstration data seeder for UrbanPulse.

All seeded records are clearly labeled as demonstration data.
Run from backend/: python -m app.scripts.seed
"""

import sys
from datetime import UTC, date, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.v1.departments import ensure_default_departments
from app.api.v1.locations import ensure_default_zones
from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models.auth import User, UserRole
from app.models.civic_ops import RoadIssue, WasteCollection, WasteVehicle, WaterIssue
from app.models.complaint import Complaint, ComplaintStatus, ComplaintStatusHistory
from app.models.department import Officer
from app.models.field_ops import FieldTask
from app.models.geo import Location
from app.models.system import Announcement, Notification
from app.permissions.rbac import RoleName
from app.services.auth_service import ensure_default_roles
from app.services.complaint_service import ensure_default_categories


def _get_or_create_user(
    db: Session, email: str, full_name: str, password: str, role_id: int
) -> User:
    user = db.scalar(select(User).where(User.email == email))
    if user is None:
        user = User(
            email=email,
            full_name=full_name,
            password_hash=hash_password(password),
            is_active=True,
        )
        db.add(user)
        db.flush()
        db.add(UserRole(user_id=user.id, role_id=role_id))
    return user


def seed_all(db: Session) -> None:
    """Populate realistic, clearly labeled demonstration data."""
    roles = ensure_default_roles(db)
    depts = ensure_default_departments(db)
    zones = ensure_default_zones(db)
    categories = ensure_default_categories(db)

    # 1. Demo users across all 5 roles
    admin = _get_or_create_user(
        db, "admin@urbanpulse.org", "[DEMO] City Administrator", "DemoPass123!",
        roles[RoleName.CITY_ADMIN.value].id,
    )
    _get_or_create_user(
        db, "deptadmin@urbanpulse.org", "[DEMO] Dept Administrator", "DemoPass123!",
        roles[RoleName.DEPARTMENT_ADMIN.value].id,
    )
    _get_or_create_user(
        db, "supervisor@urbanpulse.org", "[DEMO] Dept Supervisor", "DemoPass123!",
        roles[RoleName.DEPARTMENT_SUPERVISOR.value].id,
    )
    officer_user = _get_or_create_user(
        db, "officer@urbanpulse.org", "[DEMO] Field Officer Vikram", "DemoPass123!",
        roles[RoleName.FIELD_OFFICER.value].id,
    )
    citizen = _get_or_create_user(
        db, "citizen@urbanpulse.org", "[DEMO] Citizen Aarav", "DemoPass123!",
        roles[RoleName.CITIZEN.value].id,
    )
    db.flush()

    # 2. Officer profile
    officer = db.scalar(select(Officer).where(Officer.user_id == officer_user.id))
    if officer is None:
        officer = Officer(
            user_id=officer_user.id,
            department_id=depts[0].id,
            badge_number="DEMO-OFF-001",
            specialization="Sanitation & Field Inspection",
            zone_id=zones[0].id,
        )
        db.add(officer)
        db.flush()

    # 3. Demo Complaints
    if db.scalar(select(Complaint).where(Complaint.complaint_code == "UP-2026-00001")) is None:
        loc1 = Location(
            zone_id=zones[0].id,
            address_line="[DEMO] 12 North Park Avenue",
            latitude=12.992,
            longitude=77.592,
        )
        db.add(loc1)
        db.flush()
        c1 = Complaint(
            complaint_code="UP-2026-00001",
            citizen_id=citizen.id,
            category_id=categories[0].id,
            department_id=depts[0].id,
            location_id=loc1.id,
            title="[DEMO] Overflowing collection bin at North Park",
            description="Demonstration complaint record for municipal triage.",
            priority="high",
            status=ComplaintStatus.IN_PROGRESS.value,
        )
        db.add(c1)
        db.flush()
        db.add(
            ComplaintStatusHistory(
                complaint_id=c1.id,
                changed_by_id=citizen.id,
                from_status=None,
                to_status=ComplaintStatus.SUBMITTED.value,
                notes="[DEMO] Submitted via Citizen Portal",
            )
        )

    # 4. Waste Vehicle & Collection
    if (
        db.scalar(
            select(WasteVehicle).where(WasteVehicle.registration_number == "DEMO-UP-101")
        )
        is None
    ):
        v = WasteVehicle(
            registration_number="DEMO-UP-101",
            vehicle_type="Electric Compactor",
            capacity_tons=6.0,
            driver_name="[DEMO] Kiran Rao",
            zone_id=zones[0].id,
        )
        db.add(v)
        db.flush()
        db.add(
            WasteCollection(
                zone_id=zones[0].id,
                vehicle_id=v.id,
                waste_category="Organic",
                scheduled_date=date.today(),
                status="completed",
                collected_tons=4.8,
                notes="[DEMO] Morning route completed",
            )
        )

    # 5. Water & Road Issues
    if db.scalar(select(WaterIssue).where(WaterIssue.issue_code == "WTR-2026-0001")) is None:
        wloc = Location(
            zone_id=zones[2].id,
            address_line="[DEMO] Central Civic Junction",
            latitude=12.9716,
            longitude=77.5946,
        )
        db.add(wloc)
        db.flush()
        db.add(
            WaterIssue(
                issue_code="WTR-2026-0001",
                zone_id=zones[2].id,
                location_id=wloc.id,
                issue_type="Pipeline Leak",
                severity="high",
                title="[DEMO] Distribution valve seepage",
                description="Demonstration water infrastructure issue.",
                status="reported",
            )
        )

    if db.scalar(select(RoadIssue).where(RoadIssue.issue_code == "RD-2026-0001")) is None:
        rloc = Location(
            zone_id=zones[1].id,
            address_line="[DEMO] East Tech Arterial Road",
            latitude=12.975,
            longitude=77.628,
        )
        db.add(rloc)
        db.flush()
        db.add(
            RoadIssue(
                issue_code="RD-2026-0001",
                zone_id=zones[1].id,
                location_id=rloc.id,
                issue_type="Pothole",
                severity="critical",
                title="[DEMO] Deep pothole near East Tech Gate",
                description="Demonstration road maintenance issue.",
                status="reported",
            )
        )

    # 6. Field Task, Notification, Announcement
    if db.scalar(select(FieldTask).where(FieldTask.task_code == "TSK-2026-0001")) is None:
        db.add(
            FieldTask(
                task_code="TSK-2026-0001",
                department_id=depts[0].id,
                officer_id=officer.id,
                title="[DEMO] Inspect North Park collection point",
                priority="high",
                status="in_progress",
                scheduled_for=datetime.now(UTC),
            )
        )

    if (
        db.scalar(
            select(Announcement).where(
                Announcement.title == "[DEMO] Scheduled Water Maintenance"
            )
        )
        is None
    ):
        db.add(
            Announcement(
                title="[DEMO] Scheduled Water Maintenance",
                body="Routine valve inspection in Central Civic Hub this Sunday 06:00–09:00.",
                published_by_id=admin.id,
            )
        )

    if db.scalar(select(Notification).where(Notification.user_id == citizen.id)) is None:
        db.add(
            Notification(
                user_id=citizen.id,
                title="[DEMO] Welcome to UrbanPulse",
                message="Your demonstration citizen account is ready.",
                category="system",
            )
        )

    db.commit()


def run_seed() -> None:
    """Execute idempotent demonstration seeding."""
    db = SessionLocal()
    try:
        seed_all(db)
        print("[OK] UrbanPulse demonstration data seeded successfully.")
    finally:
        db.close()


if __name__ == "__main__":
    try:
        run_seed()
    except Exception as exc:
        print(f"[ERROR] Seeding failed: {exc}", file=sys.stderr)
        sys.exit(1)
