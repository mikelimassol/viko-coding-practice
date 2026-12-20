"""The progress summary over real rows, with days in the user's time zone."""

from datetime import (
    UTC,
    datetime,
)
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest
from sqlalchemy import Engine

from repositories import user as user_repository
from repositories.database import session_scope
from repositories.models import Attempt
from services import progress
from services.catalog import (
    Catalog,
    load_catalog,
)
from services.models import Progress
from tests.helpers import write_exercise


@pytest.fixture
def catalog(tmp_path: Path) -> Catalog:
    """Two easy exercises and a hard one."""
    for slug, difficulty in (
        ("one", "easy"),
        ("two", "easy"),
        ("three", "hard"),
    ):
        write_exercise(
            root=tmp_path,
            slug=slug,
            difficulty=difficulty,
        )
    return load_catalog(root=tmp_path)


def _user(
    engine: Engine,
    email: str = "ada@example.com",
) -> int:
    with session_scope(engine=engine) as session:
        return user_repository.create_user(
            session=session,
            email=email,
            password_hash="not-a-real-hash",
        ).id


def _attempt(
    engine: Engine,
    user_id: int,
    created_at: datetime,
    slug: str = "one",
    kind: str = "submit",
    verdict: str = "accepted",
) -> None:
    with session_scope(engine=engine) as session:
        session.add(
            instance=Attempt(
                user_id=user_id,
                exercise_slug=slug,
                kind=kind,
                code="",
                verdict=verdict,
                passed_count=0,
                total_count=0,
                sample_results=[],
                hidden_summary={} if kind == "submit" else None,
                duration_ms=0,
                created_at=created_at,
            )
        )


def _progress(
    engine: Engine,
    catalog: Catalog,
    user_id: int,
    zone: str = "UTC",
) -> Progress:
    with session_scope(engine=engine) as session:
        return progress.get_progress(
            session=session,
            catalog=catalog,
            user_id=user_id,
            time_zone=ZoneInfo(key=zone),
        )


def _at(
    day: int,
    hour: int,
) -> datetime:
    return datetime(
        year=2026,
        month=3,
        day=day,
        hour=hour,
        tzinfo=UTC,
    )


def test_counts_solved_exercises_and_submits_of_this_user_only(
    engine: Engine,
    catalog: Catalog,
) -> None:
    ada = _user(engine=engine)
    bob = _user(
        engine=engine,
        email="bob@example.com",
    )
    now = datetime.now(tz=UTC)
    for user_id, slug, kind, verdict in (
        (ada, "one", "submit", "accepted"),
        (ada, "one", "submit", "accepted"),
        (ada, "two", "run", "accepted"),
        (ada, "three", "submit", "timeout"),
        (ada, "removed", "submit", "accepted"),
        (bob, "three", "submit", "accepted"),
    ):
        _attempt(
            engine=engine,
            user_id=user_id,
            created_at=now,
            slug=slug,
            kind=kind,
            verdict=verdict,
        )
    assert _progress(
        engine=engine,
        catalog=catalog,
        user_id=ada,
    ) == Progress(
        solved_by_difficulty={"easy": 1, "medium": 0, "hard": 0},
        total_by_difficulty={"easy": 2, "medium": 0, "hard": 1},
        submits=4,
        streak_days=1,
    )


def test_a_new_user_has_no_progress(
    engine: Engine,
    catalog: Catalog,
) -> None:
    summary = _progress(
        engine=engine,
        catalog=catalog,
        user_id=_user(engine=engine),
    )
    assert summary.submits == 0
    assert summary.streak_days == 0
    assert summary.solved_by_difficulty == {"easy": 0, "medium": 0, "hard": 0}


@pytest.mark.parametrize(
    ("zone", "submits", "expected"),
    [
        # 2, 3 and 4 March, with today the 4th at 02:00.
        ("UTC", [(2, 23), (3, 12), (4, 1)], 3),
        # 23:00 on the 2nd is already the 3rd, so only two days are left.
        ("Asia/Tokyo", [(2, 23), (3, 12), (4, 1)], 2),
        # 01:00 on the 4th is still the 3rd.
        ("America/New_York", [(2, 23), (3, 12), (4, 1)], 2),
        # Today is still the 3rd there, so the 2nd was yesterday.
        ("America/New_York", [(2, 23)], 1),
        ("UTC", [(2, 23)], 0),
    ],
)
def test_streak_days_start_at_midnight_in_the_users_time_zone(
    engine: Engine,
    catalog: Catalog,
    monkeypatch: pytest.MonkeyPatch,
    zone: str,
    submits: list[tuple[int, int]],
    expected: int,
) -> None:
    user_id = _user(engine=engine)
    for day, hour in submits:
        _attempt(
            engine=engine,
            user_id=user_id,
            created_at=_at(
                day=day,
                hour=hour,
            ),
        )
    monkeypatch.setattr(
        progress,
        "current_time",
        lambda session: _at(
            day=4,
            hour=2,
        ),
    )
    assert (
        _progress(
            engine=engine,
            catalog=catalog,
            user_id=user_id,
            zone=zone,
        ).streak_days
        == expected
    )


def test_only_accepted_submits_count_toward_the_streak(
    engine: Engine,
    catalog: Catalog,
) -> None:
    user_id = _user(engine=engine)
    now = datetime.now(tz=UTC)
    for kind, verdict in (
        ("run", "accepted"),
        ("submit", "wrong_answer"),
    ):
        _attempt(
            engine=engine,
            user_id=user_id,
            created_at=now,
            kind=kind,
            verdict=verdict,
        )
    assert (
        _progress(
            engine=engine,
            catalog=catalog,
            user_id=user_id,
        ).streak_days
        == 0
    )
