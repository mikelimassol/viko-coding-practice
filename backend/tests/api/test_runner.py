"""HTTP contract of the runner status route."""

from fastapi import FastAPI
from fastapi.testclient import TestClient

from tests.helpers import FakeSandbox


def test_runner_status_reports_reason(
    app: FastAPI,
    client: TestClient,
    signed_in: None,
) -> None:
    app.state.sandbox = FakeSandbox(available=True)
    assert client.get(url="/api/runner/status").json() == {
        "available": True,
        "reason": None,
    }
    app.state.sandbox = FakeSandbox(available=False)
    response = client.get(url="/api/runner/status")
    assert response.status_code == 200
    assert response.json() == {"available": False, "reason": "Docker is not reachable"}


def test_new_routes_require_sign_in(client: TestClient) -> None:
    routes = [
        ("get", "/api/exercises"),
        ("get", "/api/exercises/echo"),
        ("put", "/api/exercises/echo/draft"),
        ("get", "/api/exercises/echo/solution"),
        ("post", "/api/exercises/echo/run"),
        ("post", "/api/exercises/echo/submit"),
        ("get", "/api/attempts"),
        ("get", "/api/attempts/1"),
        ("get", "/api/runner/status"),
    ]
    for method, path in routes:
        response = getattr(client, method)(url=path)
        assert response.status_code == 401, path
