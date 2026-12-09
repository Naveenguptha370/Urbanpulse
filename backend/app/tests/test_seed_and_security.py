"""Tests for idempotent demo seeder and HTTP security headers."""

from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.auth import User
from app.models.complaint import Complaint
from app.scripts.seed import seed_all


def test_seed_all_is_idempotent(db_session: Session) -> None:
    """Running seed_all twice succeeds without duplicate key errors."""
    seed_all(db_session)
    seed_all(db_session)

    user_count = db_session.scalar(select(func.count(User.id))) or 0
    complaint_count = db_session.scalar(select(func.count(Complaint.id))) or 0
    assert user_count == 5
    assert complaint_count == 1


def test_security_headers_present(client: TestClient) -> None:
    """Verify security headers are attached to API responses."""
    res = client.get("/api/v1/health")
    assert res.status_code == 200
    assert res.headers.get("x-content-type-options") == "nosniff"
    assert res.headers.get("x-frame-options") == "DENY"
