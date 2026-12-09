"""Tests for Departments, Field Operations, and Geographical City Intelligence."""

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models.auth import User, UserRole
from app.models.department import Officer
from app.permissions.rbac import RoleName
from app.services.auth_service import ensure_default_roles


def test_departments_tasks_inspections_and_geo(db_session: Session, client: TestClient) -> None:
    """Verify 6 default departments, task creation, inspection report, and map markers."""
    roles = ensure_default_roles(db_session)
    sup = User(
        email="deptsup@urbanpulse.org",
        full_name="Dept Supervisor",
        password_hash=hash_password("SupPass123!"),
        is_active=True,
    )
    officer_user = User(
        email="officer1@urbanpulse.org",
        full_name="Officer Vikram",
        password_hash=hash_password("OffPass123!"),
        is_active=True,
    )
    db_session.add_all([sup, officer_user])
    db_session.flush()
    db_session.add(
        UserRole(user_id=sup.id, role_id=roles[RoleName.DEPARTMENT_SUPERVISOR.value].id)
    )
    db_session.add(
        UserRole(user_id=officer_user.id, role_id=roles[RoleName.FIELD_OFFICER.value].id)
    )
    db_session.commit()

    sup_token = client.post(
        "/api/v1/auth/login",
        json={"email": "deptsup@urbanpulse.org", "password": "SupPass123!"},
    ).json()["access_token"]
    headers = {"Authorization": f"Bearer {sup_token}"}

    # 6 default departments
    depts = client.get("/api/v1/departments", headers=headers).json()
    assert len(depts) == 6

    # Attach officer record
    officer = Officer(
        user_id=officer_user.id,
        department_id=depts[0]["id"],
        badge_number="UP-OFF-001",
        specialization="Sanitation Inspection",
    )
    db_session.add(officer)
    db_session.commit()

    officers = client.get("/api/v1/officers", headers=headers).json()
    assert len(officers) == 1

    # Create task & submit inspection
    task_res = client.post(
        "/api/v1/tasks",
        headers=headers,
        json={
            "department_id": depts[0]["id"],
            "officer_id": officer.id,
            "title": "Inspect Sector 4 waste transfer point",
            "priority": "high",
        },
    )
    assert task_res.status_code == 201
    task_id = task_res.json()["id"]

    insp_res = client.post(
        f"/api/v1/tasks/{task_id}/inspections",
        headers=headers,
        json={
            "findings": "Bin sensor jammed; cleared and verified capacity.",
            "recommendation": "Schedule extra pickup on Fridays",
        },
    )
    assert insp_res.status_code == 201

    # Zones & markers
    zones = client.get("/api/v1/locations/zones").json()
    assert len(zones) == 5

    # Report a water issue and verify it appears on map markers
    client.post(
        "/api/v1/water/issues",
        headers=headers,
        json={
            "zone_id": zones[0]["id"],
            "address_line": "North Ring Road",
            "latitude": 12.995,
            "longitude": 77.590,
            "issue_type": "Pipe Leak",
            "severity": "high",
            "title": "North main leak",
            "description": "Valve seepage",
        },
    )
    markers = client.get("/api/v1/locations/markers?layer=water", headers=headers).json()
    assert len(markers) == 1
    assert markers[0]["layer"] == "water"
