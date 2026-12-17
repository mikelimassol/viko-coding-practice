"""The health check against a real database."""

from fastapi.testclient import TestClient


def test_health_reports_ok(client: TestClient) -> None:
    response = client.get(url="/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
