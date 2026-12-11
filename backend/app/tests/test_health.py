"""Health endpoint smoke test."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_check_returns_ok() -> None:
    """Verify /api/v1/health returns HTTP 200 and expected payload."""
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["service"] == "UrbanPulse"
    assert data["environment"] == "development"
    assert data["database"] == "connected"
    assert "timestamp" in data
    assert isinstance(data["uptime_seconds"], int)
    assert data["uptime_seconds"] >= 0
    assert data["checks"]["database"] == "connected"
