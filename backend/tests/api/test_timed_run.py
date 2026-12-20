"""HTTP contract of the timed test routes."""

import pytest
from fastapi.testclient import TestClient

from exceptions import TimedRunOpenError
from services import timed_run
from services.models import (
    Exercise,
    OpenTimedRun,
)

START = "/api/exercises/echo/timed-run"
RUN = OpenTimedRun(
    slug="echo",
    title="Echo",
    time_limit_seconds=900,
    remaining_ms=899_500,
)
RUN_JSON = {
    "slug": "echo",
    "title": "Echo",
    "timeLimitSeconds": 900,
    "remainingMs": 899_500,
}


def test_start_passes_the_limit_and_returns_the_test(
    client: TestClient,
    signed_in: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    seen: list[tuple[int, str, int]] = []

    def fake(
        session: object,
        catalog: object,
        user_id: int,
        exercise: Exercise,
        time_limit_seconds: int,
    ) -> OpenTimedRun:
        seen.append((user_id, exercise.meta.slug, time_limit_seconds))
        return RUN

    monkeypatch.setattr(timed_run, "start", fake)
    response = client.post(
        url=START,
        json={"timeLimitSeconds": 900},
    )
    assert response.status_code == 201
    assert response.json() == RUN_JSON
    assert seen == [(1, "echo", 900)]


def test_start_is_409_while_another_test_is_open(
    client: TestClient,
    signed_in: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fake(**kwargs: object) -> None:
        raise TimedRunOpenError

    monkeypatch.setattr(timed_run, "start", fake)
    response = client.post(
        url=START,
        json={"timeLimitSeconds": 900},
    )
    assert response.status_code == 409
    assert "still running" in response.json()["detail"]


def test_start_of_an_unknown_exercise_is_404(
    client: TestClient,
    signed_in: None,
) -> None:
    response = client.post(
        url="/api/exercises/nope/timed-run",
        json={"timeLimitSeconds": 900},
    )
    assert response.status_code == 404


@pytest.mark.parametrize(
    argnames="limit",
    argvalues=[0, -1, 14_401, 1.5, None],
)
def test_start_with_an_invalid_limit_is_422(
    client: TestClient,
    signed_in: None,
    limit: float | None,
) -> None:
    response = client.post(
        url=START,
        json={"timeLimitSeconds": limit},
    )
    assert response.status_code == 422


@pytest.mark.parametrize(
    argnames=("run", "expected"),
    argvalues=[
        (None, None),
        (RUN, RUN_JSON),
    ],
)
def test_read_returns_the_open_test_or_null(
    client: TestClient,
    signed_in: None,
    monkeypatch: pytest.MonkeyPatch,
    run: OpenTimedRun | None,
    expected: dict[str, object] | None,
) -> None:
    monkeypatch.setattr(timed_run, "get_open", lambda session, catalog, user_id: run)
    assert client.get(url="/api/timed-run").json() == {"timedRun": expected}


def test_end_is_an_empty_204(
    client: TestClient,
    signed_in: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    ended: list[int] = []
    monkeypatch.setattr(
        timed_run,
        "end",
        lambda session, user_id: ended.append(user_id),
    )
    response = client.post(url="/api/timed-run/end")
    assert response.status_code == 204
    assert ended == [1]
