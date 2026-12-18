"""HTTP contract for health, static pages, unknown API paths, CORS and naming."""

import re
from pathlib import Path
from unittest.mock import create_autospec

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from api.dependencies import get_session
from exceptions import CatalogError
from main import create_app
from tests.helpers import (
    UNUSED_DATABASE_URL,
    write_exercise,
)


def test_health_reports_ok_when_the_database_answers(
    app: FastAPI,
    client: TestClient,
) -> None:
    app.dependency_overrides[get_session] = lambda: create_autospec(
        spec=Session,
        instance=True,
    )
    response = client.get(url="/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_health_reports_503_when_the_database_is_down(client: TestClient) -> None:
    response = client.get(url="/api/health")
    assert response.status_code == 503
    assert response.json() == {"detail": "The database is unavailable."}


@pytest.mark.parametrize(
    argnames=("path", "body"),
    argvalues=[
        ("/", "<h1>Problems</h1>"),
        ("/problem/?slug=binary-search", "<h1>Workspace</h1>"),
    ],
)
def test_serves_exported_pages(
    client: TestClient,
    path: str,
    body: str,
) -> None:
    response = client.get(url=path)
    assert response.status_code == 200
    assert response.text == body


def test_unknown_page_serves_the_frontend_404(client: TestClient) -> None:
    response = client.get(url="/no-such-page/")
    assert response.status_code == 404
    assert response.text == "<h1>Page not found</h1>"


@pytest.mark.parametrize(
    argnames=("method", "path"),
    argvalues=[
        ("GET", "/api/no-such-route"),
        ("POST", "/api/no-such-route"),
        ("DELETE", "/api/no-such-route"),
        ("GET", "/api"),
        ("POST", "/api/health"),
    ],
)
def test_unknown_api_path_returns_json_404(
    client: TestClient,
    method: str,
    path: str,
) -> None:
    response = client.request(
        method=method,
        url=path,
    )
    assert response.status_code == 404
    assert response.json()["detail"].startswith("No API route for /api")


def test_head_on_an_unknown_api_path_is_not_the_frontend_404(
    client: TestClient,
) -> None:
    response = client.head(url="/api/no-such-route")
    assert response.status_code == 404
    assert response.headers["content-type"] == "application/json"


def test_requires_a_database_url(
    monkeypatch: pytest.MonkeyPatch,
    frontend_export: Path,
) -> None:
    monkeypatch.delenv(
        name="DATABASE_URL",
        raising=False,
    )
    with pytest.raises(expected_exception=KeyError):
        create_app(frontend_export=frontend_export)


@pytest.mark.parametrize(
    argnames=("cors_origins", "allowed"),
    argvalues=[
        (None, None),
        ("http://localhost:5173, http://localhost:3000", "http://localhost:3000"),
    ],
)
def test_cors_allows_only_configured_origins(
    monkeypatch: pytest.MonkeyPatch,
    frontend_export: Path,
    cors_origins: str | None,
    allowed: str | None,
) -> None:
    if cors_origins is None:
        monkeypatch.delenv(
            name="CORS_ORIGINS",
            raising=False,
        )
    else:
        monkeypatch.setenv(
            name="CORS_ORIGINS",
            value=cors_origins,
        )
    app = create_app(
        frontend_export=frontend_export,
        database_url=UNUSED_DATABASE_URL,
    )
    with TestClient(app=app) as client:
        response = client.options(
            url="/api/health",
            headers={
                "Origin": "http://localhost:3000",
                "Access-Control-Request-Method": "GET",
            },
        )
    assert response.headers.get("access-control-allow-origin") == allowed


def test_cors_refuses_any_origin_with_credentials(
    monkeypatch: pytest.MonkeyPatch,
    frontend_export: Path,
) -> None:
    monkeypatch.setenv(
        name="CORS_ORIGINS",
        value="*",
    )
    with pytest.raises(
        expected_exception=ValueError,
        match="not '\\*'",
    ):
        create_app(
            frontend_export=frontend_export,
            database_url=UNUSED_DATABASE_URL,
        )


def test_every_api_name_is_camel_case(app: FastAPI) -> None:
    openapi = app.openapi()
    names = {
        f"{name}.{prop}"
        for name, schema in openapi["components"]["schemas"].items()
        for prop in schema.get("properties", {})
    } | {
        f"{path} {method}.{parameter['name']}"
        for path, operations in openapi["paths"].items()
        for method, operation in operations.items()
        for parameter in operation.get("parameters", [])
    }
    assert names
    assert not {
        name
        for name in names
        if not re.fullmatch(
            pattern=r"[a-z][a-zA-Z0-9]*",
            string=name.rsplit(
                sep=".",
                maxsplit=1,
            )[1],
        )
    }


@pytest.mark.parametrize(
    argnames=("value", "allowed"),
    argvalues=[
        (None, False),
        ("false", False),
        ("true", True),
        ("TRUE", True),
    ],
)
def test_allow_signup_is_read_from_the_environment(
    frontend_export: Path,
    monkeypatch: pytest.MonkeyPatch,
    value: str | None,
    allowed: bool,
) -> None:
    if value is None:
        monkeypatch.delenv(
            name="ALLOW_SIGNUP",
            raising=False,
        )
    else:
        monkeypatch.setenv(
            name="ALLOW_SIGNUP",
            value=value,
        )
    app = create_app(
        frontend_export=frontend_export,
        database_url=UNUSED_DATABASE_URL,
    )
    assert app.state.allow_sign_up is allowed


def test_app_refuses_to_start_with_an_invalid_exercise(
    frontend_export: Path,
    tmp_path: Path,
) -> None:
    root = tmp_path / "bad"
    root.mkdir()
    write_exercise(
        root=root,
        topics=["cooking"],
    )
    with pytest.raises(
        CatalogError,
        match="topics",
    ):
        create_app(
            frontend_export=frontend_export,
            database_url=UNUSED_DATABASE_URL,
            exercises_dir=root,
        )
