"""Run and Submit through the whole app, on the real runner image and PostgreSQL."""

from collections.abc import Iterator
from pathlib import Path

import docker
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine

from main import create_app
from services.sandbox import (
    RUNNER_LABEL,
    DockerSandbox,
)
from tests.helpers import sign_up

EXERCISE = Path(__file__).resolve().parents[3] / "exercises" / "binary-search"
STARTER = (EXERCISE / "starter.py").read_text(encoding="utf-8")
SOLUTION = (EXERCISE / "solution.py").read_text(encoding="utf-8")


@pytest.fixture
def client(
    engine: Engine,
    database_url: str,
    runner_image: None,
    tmp_path: Path,
) -> Iterator[TestClient]:
    """The whole app with the real catalog, database and sandbox."""
    app = create_app(
        frontend_export=tmp_path,
        database_url=database_url,
    )
    app.state.sandbox = DockerSandbox(client_factory=docker.from_env)
    with TestClient(app=app) as test_client:
        yield test_client
    assert (
        docker.from_env().containers.list(
            all=True,
            filters={"label": RUNNER_LABEL},
        )
        == []
    )


def test_binary_search_through_the_api(client: TestClient) -> None:
    sign_up(client=client)
    assert client.get(url="/api/runner/status").json()["available"] is True
    starter = client.post(
        url="/api/exercises/binary-search/submit",
        json={"code": STARTER},
    ).json()
    assert starter["verdict"] != "accepted"
    solved = client.post(
        url="/api/exercises/binary-search/submit",
        json={"code": SOLUTION},
    ).json()
    assert solved["verdict"] == "accepted"
    assert solved["hiddenSummary"] == {
        "total": 9,
        "passed": 9,
        "failed": 0,
        "errors": 0,
        "timeouts": 0,
        "notRun": 0,
        "firstFailure": None,
    }
    assert client.get(url="/api/exercises/binary-search").json()["status"] == "solved"
    run = client.post(
        url="/api/exercises/binary-search/run",
        json={"code": "x = 1\0"},
    ).json()
    assert run["verdict"] == "syntax_error"
