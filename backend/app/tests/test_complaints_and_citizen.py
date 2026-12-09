"""Tests for Citizen Management and Smart Complaint Lifecycle."""

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models.auth import User, UserRole
from app.models.department import Department
from app.permissions.rbac import RoleName
from app.services.auth_service import ensure_default_roles


def _register_and_get_token(client: TestClient, email: str, name: str) -> str:
    res = client.post(
        "/api/v1/auth/register",
        json={"email": email, "full_name": name, "password": "Password123!"},
    )
    assert res.status_code == 201
    return res.json()["access_token"]


def test_citizen_profile_and_activity(client: TestClient) -> None:
    """Citizen can read/update profile and view personal activity summary."""
    token = _register_and_get_token(client, "meera@urbanpulse.org", "Meera Nair")
    headers = {"Authorization": f"Bearer {token}"}

    res = client.get("/api/v1/users/me/profile", headers=headers)
    assert res.status_code == 200
    assert res.json()["full_name"] == "Meera Nair"

    patch_res = client.patch(
        "/api/v1/users/me/profile",
        headers=headers,
        json={"address_line": "42 MG Road", "ward_number": "Ward 12", "notify_email": False},
    )
    assert patch_res.status_code == 200
    assert patch_res.json()["ward_number"] == "Ward 12"
    assert patch_res.json()["notify_email"] is False

    act_res = client.get("/api/v1/users/me/activity", headers=headers)
    assert act_res.status_code == 200
    assert act_res.json()["total_complaints"] == 0


def test_complaint_lifecycle_and_rbac(db_session: Session, client: TestClient) -> None:
    """Test complaint submission, assignment, state machine, and citizen feedback."""
    roles = ensure_default_roles(db_session)
    dept = Department(code="SAN", name="Sanitation Department", sla_hours=24)
    db_session.add(dept)
    supervisor = User(
        email="sup@urbanpulse.org",
        full_name="Supervisor Raj",
        password_hash=hash_password("SupPass123!"),
        is_active=True,
    )
    db_session.add(supervisor)
    db_session.flush()
    db_session.add(
        UserRole(
            user_id=supervisor.id,
            role_id=roles[RoleName.DEPARTMENT_SUPERVISOR.value].id,
        )
    )
    db_session.commit()

    citizen_token = _register_and_get_token(client, "ravi@urbanpulse.org", "Ravi Kumar")
    citizen_headers = {"Authorization": f"Bearer {citizen_token}"}

    sup_login = client.post(
        "/api/v1/auth/login",
        json={"email": "sup@urbanpulse.org", "password": "SupPass123!"},
    )
    sup_headers = {"Authorization": f"Bearer {sup_login.json()['access_token']}"}

    # Fetch categories
    cats = client.get("/api/v1/complaints/categories").json()
    assert len(cats) == 8

    # Submit complaint
    create_res = client.post(
        "/api/v1/complaints",
        headers=citizen_headers,
        json={
            "category_id": cats[0]["id"],
            "title": "Overflowing waste bin near park",
            "description": "The municipal waste bin at the east gate has overflowed for 2 days.",
            "priority": "high",
            "location": {
                "address_line": "East Park Gate, Sector 4",
                "latitude": 12.975,
                "longitude": 77.601,
            },
        },
    )
    assert create_res.status_code == 201
    complaint_id = create_res.json()["id"]
    assert create_res.json()["status"] == "submitted"

    # Citizen cannot assign
    forbid_res = client.post(
        f"/api/v1/complaints/{complaint_id}/assign",
        headers=citizen_headers,
        json={"department_id": dept.id},
    )
    assert forbid_res.status_code == 403

    # Supervisor assigns
    assign_res = client.post(
        f"/api/v1/complaints/{complaint_id}/assign",
        headers=sup_headers,
        json={"department_id": dept.id, "notes": "Dispatching sanitation crew"},
    )
    assert assign_res.status_code == 200
    assert assign_res.json()["status"] == "assigned"

    # Invalid transition: assigned -> closed directly fails
    bad_trans = client.post(
        f"/api/v1/complaints/{complaint_id}/status",
        headers=sup_headers,
        json={"status": "closed"},
    )
    assert bad_trans.status_code == 422

    # Valid transitions: assigned -> in_progress -> resolved
    assert (
        client.post(
            f"/api/v1/complaints/{complaint_id}/status",
            headers=sup_headers,
            json={"status": "in_progress", "notes": "Crew on site"},
        ).status_code
        == 200
    )
    res_done = client.post(
        f"/api/v1/complaints/{complaint_id}/status",
        headers=sup_headers,
        json={"status": "resolved", "notes": "Area cleaned"},
    )
    assert res_done.status_code == 200
    assert len(res_done.json()["status_history"]) == 4

    # Citizen submits feedback
    fb_res = client.post(
        f"/api/v1/complaints/{complaint_id}/feedback",
        headers=citizen_headers,
        json={"rating": 5, "comment": "Quick cleanup!"},
    )
    assert fb_res.status_code == 201
    assert fb_res.json()["rating"] == 5
