"""Tests for Waste, Water, and Road Infrastructure modules."""

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models.auth import User, UserRole
from app.permissions.rbac import RoleName
from app.services.auth_service import ensure_default_roles


def _login_supervisor(db_session: Session, client: TestClient) -> dict[str, str]:
    roles = ensure_default_roles(db_session)
    sup = User(
        email="ops@urbanpulse.org",
        full_name="Ops Supervisor",
        password_hash=hash_password("OpsPass123!"),
        is_active=True,
    )
    db_session.add(sup)
    db_session.flush()
    db_session.add(
        UserRole(user_id=sup.id, role_id=roles[RoleName.DEPARTMENT_SUPERVISOR.value].id)
    )
    db_session.commit()
    res = client.post(
        "/api/v1/auth/login",
        json={"email": "ops@urbanpulse.org", "password": "OpsPass123!"},
    )
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def test_waste_vehicles_collections_and_stats(db_session: Session, client: TestClient) -> None:
    """Verify waste vehicle creation, collection scheduling, and DB stats."""
    headers = _login_supervisor(db_session, client)

    v_res = client.post(
        "/api/v1/waste/vehicles",
        headers=headers,
        json={
            "registration_number": "KA-01-UP-101",
            "vehicle_type": "Compactor Truck",
            "capacity_tons": 8.5,
            "driver_name": "Kiran Rao",
        },
    )
    assert v_res.status_code == 201
    v_id = v_res.json()["id"]

    c_res = client.post(
        "/api/v1/waste/collections",
        headers=headers,
        json={
            "vehicle_id": v_id,
            "waste_category": "Organic",
            "scheduled_date": "2026-12-09",
            "status": "completed",
            "collected_tons": 6.2,
        },
    )
    assert c_res.status_code == 201

    stats = client.get("/api/v1/waste/stats", headers=headers).json()
    assert stats["total_collections"] == 1
    assert stats["completed_collections"] == 1
    assert stats["total_tons_collected"] == 6.2


def test_water_and_road_issues_crud(db_session: Session, client: TestClient) -> None:
    """Verify water and road issue reporting, status updates, and stats."""
    headers = _login_supervisor(db_session, client)

    w_res = client.post(
        "/api/v1/water/issues",
        headers=headers,
        json={
            "address_line": "14 Lake View Road",
            "issue_type": "Main Pipe Leak",
            "severity": "high",
            "title": "Burst distribution valve",
            "description": "Heavy water leakage near junction.",
        },
    )
    assert w_res.status_code == 201
    w_id = w_res.json()["id"]
    assert (
        client.patch(
            f"/api/v1/water/issues/{w_id}",
            headers=headers,
            json={"status": "resolved"},
        ).status_code
        == 200
    )
    assert client.get("/api/v1/water/stats", headers=headers).json()["resolved_issues"] == 1

    r_res = client.post(
        "/api/v1/roads/issues",
        headers=headers,
        json={
            "address_line": "MG Crossroad",
            "issue_type": "Pothole",
            "severity": "critical",
            "title": "Deep pothole on arterial lane",
            "description": "Poses traffic hazard during peak hours.",
        },
    )
    assert r_res.status_code == 201
    r_id = r_res.json()["id"]
    assert (
        client.patch(
            f"/api/v1/roads/issues/{r_id}",
            headers=headers,
            json={"status": "repaired", "inspection_notes": "Resurfaced with asphalt"},
        ).status_code
        == 200
    )
    assert client.get("/api/v1/roads/stats", headers=headers).json()["repaired_issues"] == 1
