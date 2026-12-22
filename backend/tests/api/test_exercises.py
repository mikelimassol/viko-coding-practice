"""HTTP contract of the exercise routes that needs no database."""

import json
from datetime import (
    UTC,
    datetime,
)
from pathlib import Path
from typing import Any

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from exceptions import (
    RunnerBusyError,
    RunnerUnavailableError,
)
from services import (
    attempts,
    draft,
    timed_run,
)
from services.catalog import (
    Catalog,
    load_catalog,
)
from services.favourites import FILE_NAME
from services.judge import judge
from services.models import (
    AttemptDetail,
    Exercise,
    ExerciseStatus,
    Kind,
    SandboxOutput,
)
from services.sandbox import (
    Sandbox,
    build_payload,
)
from tests.helpers import (
    EXPLANATION,
    HIDDEN_SENTINEL,
    FakeSandbox,
    ok_result,
)

HIDDEN_KEYS = {
    "total",
    "passed",
    "failed",
    "errors",
    "timeouts",
    "notRun",
    "firstFailure",
}

ECHO_OUTPUT = SandboxOutput(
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


def _fake_judge_and_record(
    engine: object,
    sandbox: Sandbox,
    user_id: int,
    exercise: Exercise,
    kind: Kind,
    code: str,
) -> AttemptDetail:
    """Judge without a database: the real sandbox call and judge, a canned row."""
    status = sandbox.status()
    if not status.available:
        raise RunnerUnavailableError(reason=status.reason or "")
    outcome = judge(
        exercise=exercise,
        kind=kind,
        output=sandbox.run(
            payload=build_payload(
                exercise=exercise,
                kind=kind,
                code=code,
            ),
            wall_clock=5,
        ),
    )
    return AttemptDetail(
        id=1,
        slug=exercise.meta.slug,
        title=exercise.meta.title,
        difficulty=exercise.meta.difficulty,
        kind=kind,
        verdict=outcome.verdict,
        passed_count=outcome.passed_count,
        total_count=outcome.total_count,
        duration_ms=outcome.duration_ms,
        created_at=datetime.now(tz=UTC),
        code=code,
        sample_results=outcome.sample_results,
        hidden_summary=outcome.hidden_summary,
        syntax_error=outcome.syntax_error,
    )


@pytest.fixture
def no_database(monkeypatch: pytest.MonkeyPatch) -> None:
    """Replace the services that would touch the database."""
    statuses: dict[str, ExerciseStatus] = {"echo": "solved"}
    monkeypatch.setattr(attempts, "statuses", lambda session, user_id: statuses)
    monkeypatch.setattr(timed_run, "best_times", lambda session, user_id: {"echo": 95})
    monkeypatch.setattr(draft, "get_draft", lambda session, user_id, slug: "x = 1")
    monkeypatch.setattr(draft, "save_draft", lambda session, user_id, slug, code: None)
    monkeypatch.setattr(attempts, "judge_and_record", _fake_judge_and_record)


def test_list_filters_and_reports_status(
    client: TestClient,
    signed_in: None,
    no_database: None,
) -> None:
    everything = client.get(url="/api/exercises")
    assert everything.status_code == 200
    assert everything.json()["items"] == [
        {
            "slug": "echo",
            "title": "Echo",
            "difficulty": "easy",
            "topics": ["strings"],
            "pattern": "arrays-hashing",
            "favourite": False,
            "status": "solved",
            "bestTimeSeconds": 95,
        }
    ]
    assert client.get(
        url="/api/exercises",
        params={"difficulty": "hard"},
    ).json() == {"items": []}
    assert client.get(
        url="/api/exercises",
        params={"q": "ech"},
    ).json()["items"]


@pytest.fixture
def echo_is_favourite(exercises_dir: Path) -> None:
    """Make ``echo`` a favourite; ask for it before ``client``, which loads the list."""
    (exercises_dir / FILE_NAME).write_text('["echo"]')


def test_list_and_detail_mark_a_favourite(
    echo_is_favourite: None,
    client: TestClient,
    signed_in: None,
    no_database: None,
) -> None:
    (item,) = client.get(url="/api/exercises").json()["items"]
    assert item["favourite"] is True
    assert client.get(url="/api/exercises/echo").json()["favourite"] is True


def test_detail_has_samples_but_no_hidden_data(
    client: TestClient,
    signed_in: None,
    no_database: None,
) -> None:
    response = client.get(url="/api/exercises/echo")
    assert response.status_code == 200
    body = response.json()
    assert HIDDEN_SENTINEL not in response.text
    assert "return value" not in body["starter"]
    assert body["draft"] == "x = 1"
    assert body["status"] == "solved"
    assert body["bestTimeSeconds"] == 95
    assert body["timeLimitMs"] == 1000
    assert len(body["samples"]) == 2
    assert "solution" not in body
    assert "explanation" not in body
    assert "hidden" not in body


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("get", "/api/exercises/nope"),
        ("put", "/api/exercises/nope/draft"),
        ("get", "/api/exercises/nope/solution"),
        ("post", "/api/exercises/nope/run"),
        ("post", "/api/exercises/nope/submit"),
    ],
)
def test_unknown_slug_is_404_on_every_slug_route(
    client: TestClient,
    signed_in: None,
    no_database: None,
    method: str,
    path: str,
) -> None:
    kwargs: dict[str, Any] = {} if method == "get" else {"json": {"code": "x = 1"}}
    response = getattr(client, method)(
        url=path,
        **kwargs,
    )
    assert response.status_code == 404


def test_solution_returns_the_code_and_its_explanation(
    client: TestClient,
    signed_in: None,
) -> None:
    response = client.get(url="/api/exercises/echo/solution")
    solution = response.json()
    assert solution.keys() == {"code", "explanation", "dryRuns"}
    assert solution["code"] == "def echo(value):\n    return value\n"
    assert solution["explanation"] == EXPLANATION


def test_solution_returns_the_dry_runs(
    app: FastAPI,
    client: TestClient,
    exercises_dir: Path,
    signed_in: None,
) -> None:
    row = {"type": "row", "label": "All", "cells": [{"text": "7", "tone": "blue"}]}
    tree = {"type": "tree", "label": "Tree", "nodes": [{"text": "1"}, None]}
    sections = [{"title": "Look", "code": "return value", "figures": [row, tree]}]
    (exercises_dir / "echo" / "dry_run.json").write_text(
        data=json.dumps(obj=[{"sections": sections}] * 2)
    )
    app.state.catalog = load_catalog(root=exercises_dir)
    response = client.get(url="/api/exercises/echo/solution")
    first = response.json()["dryRuns"][0]["sections"][0]
    assert first["code"] == "return value"
    assert first["figures"] == [
        {
            "type": "row",
            "label": "All",
            "cells": [{"text": "7", "tone": "blue", "strike": False, "note": ""}],
            "joiner": "",
            "result": [],
        },
        {
            "type": "tree",
            "label": "Tree",
            "nodes": [
                {"text": "1", "tone": "plain", "strike": False, "note": ""},
                None,
            ],
        },
    ]


def test_code_over_20_kb_is_422(
    client: TestClient,
    signed_in: None,
    no_database: None,
) -> None:
    too_big = client.put(
        url="/api/exercises/echo/draft",
        json={"code": "é" * 10_241},
    )
    assert too_big.status_code == 422
    assert (
        client.put(
            url="/api/exercises/echo/draft",
            json={"code": "a" * 20_480},
        ).status_code
        == 204
    )
    assert (
        client.post(
            url="/api/exercises/echo/run",
            json={"code": "é" * 10_241},
        ).status_code
        == 422
    )


def test_run_returns_503_with_setup_message_when_runner_unavailable(
    app: FastAPI,
    client: TestClient,
    signed_in: None,
    no_database: None,
) -> None:
    app.state.sandbox = FakeSandbox(available=False)
    response = client.post(
        url="/api/exercises/echo/run",
        json={"code": "def echo(value):\n    return value\n"},
    )
    assert response.status_code == 503
    assert response.json()["detail"] == (
        "Code runner unavailable: Docker is not reachable. "
        "Start Docker and run scripts/start-mac.sh (it builds the runner image)."
    )


def test_run_returns_503_when_the_runner_is_busy(
    app: FastAPI,
    client: TestClient,
    signed_in: None,
    no_database: None,
) -> None:
    app.state.sandbox = FakeSandbox(error=RunnerBusyError())
    response = client.post(
        url="/api/exercises/echo/run",
        json={"code": "def echo(value):\n    return value\n"},
    )
    assert response.status_code == 503
    assert response.json()["detail"] == (
        "Code runner busy. Wait a moment and try again."
    )


def test_submit_response_carries_only_the_hidden_summary(
    app: FastAPI,
    client: TestClient,
    signed_in: None,
    no_database: None,
) -> None:
    app.state.sandbox = FakeSandbox(outputs=[ECHO_OUTPUT])
    response = client.post(
        url="/api/exercises/echo/submit",
        json={"code": "def echo(value):\n    return value\n"},
    )
    assert response.status_code == 200
    assert HIDDEN_SENTINEL not in response.text
    body = response.json()
    assert body["verdict"] == "accepted"
    assert set(body["hiddenSummary"]) == HIDDEN_KEYS
    assert body["hiddenSummary"]["total"] == 3


def test_catalog_on_app_state_is_the_one_the_routes_read(app: FastAPI) -> None:
    assert isinstance(app.state.catalog, Catalog)


def test_code_with_a_nul_is_accepted_by_the_schema(
    client: TestClient,
    signed_in: None,
    no_database: None,
) -> None:
    response = client.put(
        url="/api/exercises/echo/draft",
        json={"code": "x = 1\0"},
    )
    assert response.status_code == 204


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("put", "/api/exercises/echo/draft"),
        ("post", "/api/exercises/echo/submit"),
    ],
)
@pytest.mark.parametrize(
    "code",
    ["secret_name = '\ud800'", "secret_name = 1 #" + "x" * 20_480],
    ids=["lone-surrogate", "over-limit"],
)
def test_rejected_code_is_422_and_not_echoed(
    client: TestClient,
    signed_in: None,
    no_database: None,
    method: str,
    path: str,
    code: str,
) -> None:
    response = client.request(
        method=method,
        url=path,
        # ASCII JSON: the surrogate travels as an escape, as a browser sends it.
        content=json.dumps({"code": code}),
        headers={"Content-Type": "application/json"},
    )
    assert response.status_code == 422
    assert "secret_name" not in response.text
    (error,) = response.json()["detail"]
    assert set(error) == {"loc", "msg", "type"}
    assert error["loc"] == ["body", "code"]


def test_malformed_json_is_422_and_not_echoed(
    client: TestClient,
    signed_in: None,
    no_database: None,
) -> None:
    response = client.put(
        url="/api/exercises/echo/draft",
        content='{"code": "secret_name',
        headers={"Content-Type": "application/json"},
    )
    assert response.status_code == 422
    assert "secret_name" not in response.text
