"""The database itself rejects invalid rows and cleans up after a deleted user."""

from typing import Any

import psycopg
import pytest
from sqlalchemy import (
    Engine,
    delete,
    func,
    select,
)
from sqlalchemy.exc import IntegrityError

from repositories.database import session_scope
from repositories.models import (
    Attempt,
    Draft,
    TimedRun,
    TutorMessage,
    User,
    UserSession,
)


def _constraint_name(error: IntegrityError) -> str | None:
    """Name the constraint that rejected a row.

    Args:
        error: What the insert raised.

    Returns:
        The constraint's exact name in the database.
    """
    assert isinstance(error.orig, psycopg.Error)
    return error.orig.diag.constraint_name


def _add_user(engine: Engine) -> int:
    """Save a user.

    Args:
        engine: Engine of the migrated test database.

    Returns:
        The new user's id.
    """
    with session_scope(engine=engine) as session:
        user = User(
            email="ada@example.com",
            password_hash="not-a-real-hash",
        )
        session.add(instance=user)
        session.flush()
        return user.id


def _attempt(
    user_id: int,
    **changes: Any,
) -> Attempt:
    """Build a valid attempt.

    Args:
        user_id: The owner.
        **changes: Columns to set differently.

    Returns:
        The unsaved attempt.
    """
    values: dict[str, Any] = {
        "user_id": user_id,
        "exercise_slug": "binary-search",
        "kind": "run",
        "code": "pass",
        "verdict": "accepted",
        "passed_count": 2,
        "total_count": 2,
        "sample_results": [],
        "duration_ms": 5,
    }
    return Attempt(**(values | changes))


@pytest.mark.parametrize(
    argnames=("changes", "constraint"),
    argvalues=[
        ({"kind": "other"}, "ck_attempts_kind"),
        ({"verdict": "other"}, "ck_attempts_verdict"),
        ({"passed_count": -1}, "ck_attempts_passed_count"),
        ({"passed_count": 3}, "ck_attempts_total_count"),
    ],
)
def test_rejects_invalid_attempts(
    engine: Engine,
    changes: dict[str, Any],
    constraint: str,
) -> None:
    user_id = _add_user(engine=engine)
    with (
        pytest.raises(expected_exception=IntegrityError) as caught,
        session_scope(engine=engine) as session,
    ):
        session.add(
            instance=_attempt(
                user_id=user_id,
                **changes,
            )
        )
    assert _constraint_name(error=caught.value) == constraint


@pytest.mark.parametrize(
    argnames=("role", "action", "constraint"),
    argvalues=[
        ("system", "chat", "ck_tutor_messages_role"),
        ("user", "other", "ck_tutor_messages_action"),
    ],
)
def test_rejects_invalid_tutor_messages(
    engine: Engine,
    role: str,
    action: str,
    constraint: str,
) -> None:
    user_id = _add_user(engine=engine)
    with (
        pytest.raises(expected_exception=IntegrityError) as caught,
        session_scope(engine=engine) as session,
    ):
        session.add(
            instance=TutorMessage(
                user_id=user_id,
                exercise_slug="binary-search",
                role=role,
                action=action,
                content="Hello",
            )
        )
    assert _constraint_name(error=caught.value) == constraint


@pytest.mark.parametrize(
    argnames=("changes", "constraint"),
    argvalues=[
        ({"time_limit_seconds": 0}, "ck_timed_runs_time_limit_seconds"),
        (
            {"outcome": "other", "finished_at": func.now()},
            "ck_timed_runs_outcome",
        ),
        ({"outcome": "solved"}, "ck_timed_runs_finished_at"),
        ({"finished_at": func.now()}, "ck_timed_runs_finished_at"),
    ],
)
def test_rejects_invalid_timed_runs(
    engine: Engine,
    changes: dict[str, Any],
    constraint: str,
) -> None:
    user_id = _add_user(engine=engine)
    values: dict[str, Any] = {
        "user_id": user_id,
        "exercise_slug": "binary-search",
        "time_limit_seconds": 60,
    }
    with (
        pytest.raises(expected_exception=IntegrityError) as caught,
        session_scope(engine=engine) as session,
    ):
        session.add(instance=TimedRun(**(values | changes)))
    assert _constraint_name(error=caught.value) == constraint


def test_rejects_a_second_open_timed_run(engine: Engine) -> None:
    user_id = _add_user(engine=engine)
    with (
        pytest.raises(expected_exception=IntegrityError) as caught,
        session_scope(engine=engine) as session,
    ):
        for slug in ("one", "two"):
            session.add(
                instance=TimedRun(
                    user_id=user_id,
                    exercise_slug=slug,
                    time_limit_seconds=60,
                )
            )
            session.flush()
    assert _constraint_name(error=caught.value) == "uq_timed_runs_user_id_open"


def test_rejects_a_duplicate_email(engine: Engine) -> None:
    _add_user(engine=engine)
    with pytest.raises(expected_exception=IntegrityError) as caught:
        _add_user(engine=engine)
    assert _constraint_name(error=caught.value) == "uq_users_email"


def test_a_run_stores_its_hidden_summary_as_sql_null(engine: Engine) -> None:
    user_id = _add_user(engine=engine)
    with session_scope(engine=engine) as session:
        session.add(
            instance=_attempt(
                user_id=user_id,
                hidden_summary=None,
            )
        )
    with session_scope(engine=engine) as session:
        assert session.scalar(
            statement=select(Attempt.hidden_summary.is_(other=None)),
        )


def test_deleting_a_user_deletes_their_rows(engine: Engine) -> None:
    user_id = _add_user(engine=engine)
    with session_scope(engine=engine) as session:
        session.add_all(
            instances=[
                UserSession(
                    user_id=user_id,
                    token_hash="0" * 64,
                    expires_at=func.now(),
                ),
                Draft(
                    user_id=user_id,
                    exercise_slug="binary-search",
                    code="pass",
                ),
                _attempt(user_id=user_id),
                TutorMessage(
                    user_id=user_id,
                    exercise_slug="binary-search",
                    role="user",
                    action="hint",
                    content="Hello",
                ),
                TimedRun(
                    user_id=user_id,
                    exercise_slug="binary-search",
                    time_limit_seconds=60,
                ),
            ]
        )
    with session_scope(engine=engine) as session:
        session.execute(statement=delete(table=User))
    with session_scope(engine=engine) as session:
        for model in (UserSession, Draft, Attempt, TutorMessage, TimedRun):
            count = select(func.count()).select_from(model)
            assert session.scalar(statement=count) == 0


def test_two_sessions_cannot_share_a_token_hash(engine: Engine) -> None:
    user_id = _add_user(engine=engine)
    with pytest.raises(expected_exception=IntegrityError) as caught:
        with session_scope(engine=engine) as session:
            for _ in range(2):
                session.add(
                    instance=UserSession(
                        user_id=user_id,
                        token_hash="0" * 64,
                        expires_at=func.now(),
                    )
                )
                session.flush()
    assert _constraint_name(error=caught.value) == "uq_sessions_token_hash"


def test_run_with_hidden_summary_is_rejected(engine: Engine) -> None:
    user_id = _add_user(engine=engine)
    with (
        pytest.raises(expected_exception=IntegrityError) as caught,
        session_scope(engine=engine) as session,
    ):
        session.add(
            instance=_attempt(
                user_id=user_id,
                kind="run",
                hidden_summary={"total": 0},
            )
        )
    assert _constraint_name(error=caught.value) == "ck_attempts_hidden_summary"


def test_submit_without_hidden_summary_is_rejected(engine: Engine) -> None:
    user_id = _add_user(engine=engine)
    with (
        pytest.raises(expected_exception=IntegrityError) as caught,
        session_scope(engine=engine) as session,
    ):
        session.add(
            instance=_attempt(
                user_id=user_id,
                kind="submit",
                hidden_summary=None,
            )
        )
    assert _constraint_name(error=caught.value) == "ck_attempts_hidden_summary"
