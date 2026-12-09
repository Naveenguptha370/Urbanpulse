"""Authentication and RBAC unit & integration tests."""

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models.auth import User, UserRole
from app.permissions.rbac import RoleName
from app.services.auth_service import ensure_default_roles


def test_register_and_login_citizen(client: TestClient) -> None:
    """Citizen can register, login, refresh token, and fetch /me."""
    reg_res = client.post(
        "/api/v1/auth/register",
        json={
            "email": "citizen1@urbanpulse.org",
            "full_name": "Aarav Sharma",
            "phone": "+91-9876543210",
            "password": "SecurePass123!",
        },
    )
    assert reg_res.status_code == 201
    reg_data = reg_res.json()
    assert reg_data["user"]["email"] == "citizen1@urbanpulse.org"
    assert "citizen" in reg_data["user"]["roles"]
    assert reg_data["access_token"]
    assert reg_data["refresh_token"]

    # Duplicate email returns 409
    dup_res = client.post(
        "/api/v1/auth/register",
        json={
            "email": "citizen1@urbanpulse.org",
            "full_name": "Duplicate",
            "password": "SecurePass123!",
        },
    )
    assert dup_res.status_code == 409

    # Login succeeds
    login_res = client.post(
        "/api/v1/auth/login",
        json={"email": "citizen1@urbanpulse.org", "password": "SecurePass123!"},
    )
    assert login_res.status_code == 200
    token = login_res.json()["access_token"]
    refresh = login_res.json()["refresh_token"]

    # /me returns user
    me_res = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me_res.status_code == 200
    assert me_res.json()["full_name"] == "Aarav Sharma"

    # Refresh token returns new pair
    ref_res = client.post("/api/v1/auth/refresh", json={"refresh_token": refresh})
    assert ref_res.status_code == 200
    assert ref_res.json()["access_token"]


def test_invalid_login_and_unauthenticated_me(client: TestClient) -> None:
    """Invalid password or missing token returns 401."""
    res = client.post(
        "/api/v1/auth/login",
        json={"email": "nobody@urbanpulse.org", "password": "wrong"},
    )
    assert res.status_code == 401

    me_res = client.get("/api/v1/auth/me")
    assert me_res.status_code == 401


def test_role_assignment_in_db(db_session: Session, client: TestClient) -> None:
    """Verify City Admin role is preserved in /me."""
    roles = ensure_default_roles(db_session)
    admin = User(
        email="admin@urbanpulse.org",
        full_name="City Admin",
        password_hash=hash_password("AdminPass123!"),
        is_active=True,
    )
    db_session.add(admin)
    db_session.flush()
    db_session.add(UserRole(user_id=admin.id, role_id=roles[RoleName.CITY_ADMIN.value].id))
    db_session.commit()

    login_res = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@urbanpulse.org", "password": "AdminPass123!"},
    )
    assert login_res.status_code == 200
    assert "city_admin" in login_res.json()["user"]["roles"]
