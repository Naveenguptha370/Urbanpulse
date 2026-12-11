from fastapi.testclient import TestClient


def test_health_response_fields(client: TestClient) -> None:
    res = client.get("/api/v1/health")
    assert res.status_code == 200
    body = res.json()
    assert set(["status", "service", "environment", "database", "timestamp"]).issubset(
        body.keys()
    )
    assert isinstance(body["uptime_seconds"], int)
    assert body["uptime_seconds"] >= 0
    assert body["checks"]["database"] == body["database"]
