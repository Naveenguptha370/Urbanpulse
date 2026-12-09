"""Tests for Analytics, CSV/PDF Reports, Notifications, and Administration."""

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models.auth import User, UserRole
from app.permissions.rbac import RoleName
from app.services.auth_service import ensure_default_roles


def test_analytics_reports_notifications_and_admin(
    db_session: Session, client: TestClient
) -> None:
    """Verify live DB analytics, CSV/PDF exports, notifications, and admin audit logs."""
    roles = ensure_default_roles(db_session)
    admin = User(
        email="cityadmin@urbanpulse.org",
        full_name="City Admin",
        password_hash=hash_password("AdminPass123!"),
        is_active=True,
    )
    citizen = User(
        email="citizen_a@urbanpulse.org",
        full_name="Citizen A",
        password_hash=hash_password("Pass12345!"),
        is_active=True,
    )
    db_session.add_all([admin, citizen])
    db_session.flush()
    db_session.add(UserRole(user_id=admin.id, role_id=roles[RoleName.CITY_ADMIN.value].id))
    db_session.add(UserRole(user_id=citizen.id, role_id=roles[RoleName.CITIZEN.value].id))
    db_session.commit()

    admin_token = client.post(
        "/api/v1/auth/login",
        json={"email": "cityadmin@urbanpulse.org", "password": "AdminPass123!"},
    ).json()["access_token"]
    headers = {"Authorization": f"Bearer {admin_token}"}

    # Analytics overview
    ov_res = client.get("/api/v1/analytics/overview", headers=headers)
    assert ov_res.status_code == 200
    assert "kpis" in ov_res.json()

    # Reports generate + CSV + PDF
    gen_res = client.get("/api/v1/reports/generate?report_type=complaints", headers=headers)
    assert gen_res.status_code == 200

    csv_res = client.get("/api/v1/reports/export?format_type=csv", headers=headers)
    assert csv_res.status_code == 200
    assert "text/csv" in csv_res.headers["content-type"]

    pdf_res = client.get("/api/v1/reports/export?format_type=pdf", headers=headers)
    assert pdf_res.status_code == 200
    assert "application/pdf" in pdf_res.headers["content-type"]
    assert pdf_res.content[:4] == b"%PDF"

    # Admin role assignment & audit log
    role_res = client.post(
        f"/api/v1/admin/users/{citizen.id}/role",
        headers=headers,
        json={"role_name": "field_officer"},
    )
    assert role_res.status_code == 200
    assert "field_officer" in role_res.json()["roles"]

    logs = client.get("/api/v1/admin/audit-logs", headers=headers).json()
    assert len(logs) == 1
    assert logs[0]["action"] == "ROLE_ASSIGNED"

    # Announcements
    ann_res = client.post(
        "/api/v1/notifications/announcements",
        headers=headers,
        json={"title": "Scheduled Water Maintenance", "body": "Zone Central maintenance Sunday."},
    )
    assert ann_res.status_code == 201
    assert len(client.get("/api/v1/notifications/announcements").json()) == 1
