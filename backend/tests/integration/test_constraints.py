"""The database itself rejects invalid rows and cleans up after a deleted user."""

from typing import Any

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
    TutorMessage,
    User,
    UserSession,
)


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
        pytest.raises(
            expected_exception=IntegrityError,
            match=constraint,
        ),
        session_scope(engine=engine) as session,
    ):
        session.add(
            instance=_attempt(
                user_id=user_id,
                **changes,
            )
        )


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
        pytest.raises(
            expected_exception=IntegrityError,
            match=constraint,
        ),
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


def test_rejects_a_duplicate_email(engine: Engine) -> None:
    _add_user(engine=engine)
    with pytest.raises(
        expected_exception=IntegrityError,
        match="uq_users_email",
    ):
        _add_user(engine=engine)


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
            ]
        )
    with session_scope(engine=engine) as session:
        session.execute(statement=delete(table=User))
    with session_scope(engine=engine) as session:
        for model in (UserSession, Draft, Attempt, TutorMessage):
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
    assert "uq_sessions_token_hash" in str(caught.value)


def test_run_with_hidden_summary_is_rejected(engine: Engine) -> None:
    user_id = _add_user(engine=engine)
    with (
        pytest.raises(
            expected_exception=IntegrityError,
            match="ck_attempts_hidden_summary",
        ),
        session_scope(engine=engine) as session,
    ):
        session.add(
            instance=_attempt(
                user_id=user_id,
                kind="run",
                hidden_summary={"total": 0},
            )
        )


def test_submit_without_hidden_summary_is_rejected(engine: Engine) -> None:
    user_id = _add_user(engine=engine)
    with (
        pytest.raises(
            expected_exception=IntegrityError,
            match="ck_attempts_hidden_summary",
        ),
        session_scope(engine=engine) as session,
    ):
        session.add(
            instance=_attempt(
                user_id=user_id,
                kind="submit",
                hidden_summary=None,
            )
        )
