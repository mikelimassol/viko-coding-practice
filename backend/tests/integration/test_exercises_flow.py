"""Exercises, drafts, attempts and the runner API against real PostgreSQL."""

from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import Engine

from main import create_app
from services.models import SandboxOutput
from tests.helpers import (
    HIDDEN_SENTINEL,
    FakeSandbox,
    ok_result,
    sign_up,
    write_exercise,
)

ACCEPTED = SandboxOutput(
    results=[
        ok_result(
            index=0,
            value=1,
        ),
        ok_result(
            index=1,
            value="a",
        ),
        ok_result(
            index=2,
            value=2,
        ),
        ok_result(
            index=3,
            value=HIDDEN_SENTINEL,
        ),
        ok_result(
            index=4,
            value=[3],
        ),
    ],
    ended="exited",
)
CODE = "def echo(value):\n    return value\n"


@pytest.fixture
def app(
    engine: Engine,
    database_url: str,
    tmp_path: Path,
) -> FastAPI:
    """The whole app on the migrated database, with the ``echo`` exercise only."""
    exercises = tmp_path / "exercises"
    exercises.mkdir()
    write_exercise(root=exercises)
    app = create_app(
        frontend_export=tmp_path,
        database_url=database_url,
        exercises_dir=exercises,
    )
    app.state.allow_sign_up = True
    app.state.sandbox = FakeSandbox(outputs=[ACCEPTED])
    return app


@pytest.fixture
def client(app: FastAPI) -> Iterator[TestClient]:
    """A client of ``app``, with startup and shutdown run around the test."""
    with TestClient(app=app) as test_client:
        yield test_client


def test_draft_submit_status_and_history(client: TestClient) -> None:
    sign_up(client=client)
    assert client.get(url="/api/exercises/echo").json()["draft"] is None
    assert (
        client.get(url="/api/exercises").json()["items"][0]["status"] == "not_started"
    )

    saved = client.put(
        url="/api/exercises/echo/draft",
        json={"code": "x = 1"},
    )
    assert saved.status_code == 204
    detail = client.get(url="/api/exercises/echo").json()
    assert detail["draft"] == "x = 1"
    assert detail["status"] == "not_started"

    submitted = client.post(
        url="/api/exercises/echo/submit",
        json={"code": CODE},
    )
    assert submitted.status_code == 200
    attempt = submitted.json()
    assert attempt["verdict"] == "accepted"
    assert HIDDEN_SENTINEL not in submitted.text

    assert client.get(url="/api/exercises").json()["items"][0]["status"] == "solved"
    assert client.get(url="/api/exercises/echo").json()["draft"] == CODE

    listed = client.get(
        url="/api/attempts",
        params={"slug": "echo"},
    ).json()
    assert [item["id"] for item in listed["items"]] == [attempt["id"]]
    assert "code" not in listed["items"][0]
    opened = client.get(url=f"/api/attempts/{attempt['id']}")
    assert opened.status_code == 200
    assert opened.json()["code"] == CODE
    assert client.get(url="/api/attempts/999999").status_code == 404


def test_another_users_attempt_is_a_404(
    app: FastAPI,
    client: TestClient,
) -> None:
    sign_up(client=client)
    attempt = client.post(
        url="/api/exercises/echo/submit",
        json={"code": CODE},
    ).json()
    with TestClient(app=app) as other:
        sign_up(
            client=other,
            email="grace@example.com",
        )
        assert other.get(url=f"/api/attempts/{attempt['id']}").status_code == 404
        assert other.get(url="/api/attempts").json()["items"] == []
        assert other.get(url="/api/exercises").json()["items"][0]["status"] == (
            "not_started"
        )
        assert other.get(url="/api/exercises/echo").json()["draft"] is None


def test_runner_unavailable_saves_nothing(
    app: FastAPI,
    client: TestClient,
) -> None:
    sign_up(client=client)
    app.state.sandbox = FakeSandbox(available=False)
    response = client.post(
        url="/api/exercises/echo/run",
        json={"code": CODE},
    )
    assert response.status_code == 503
    assert client.get(url="/api/attempts").json()["items"] == []
    assert client.get(url="/api/exercises/echo").json()["draft"] is None
