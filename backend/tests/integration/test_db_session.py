"""A request's database session commits before the response or rolls back."""

from collections.abc import Iterator

import pytest
from fastapi import (
    FastAPI,
    HTTPException,
    status,
)
from fastapi.testclient import TestClient
from sqlalchemy import (
    Engine,
    func,
    select,
)

from api.dependencies import DbSession
from repositories.database import session_scope
from repositories.models import User


@pytest.fixture
def session_client(engine: Engine) -> Iterator[TestClient]:
    """A client of a small app whose routes save a user in different ways."""
    app = FastAPI()
    app.state.engine = engine

    @app.post(path="/save")
    def save(session: DbSession) -> None:
        session.add(instance=_user())

    @app.post(path="/save-then-fail")
    def save_then_fail(session: DbSession) -> None:
        session.add(instance=_user())
        session.flush()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT)

    with TestClient(
        app=app,
        raise_server_exceptions=False,
    ) as client:
        yield client


def _user() -> User:
    """Build a user, always with the same email.

    Returns:
        The unsaved user.
    """
    return User(
        email="ada@example.com",
        password_hash="not-a-real-hash",
    )


def _count_users(engine: Engine) -> int | None:
    """Count the saved users from a separate session.

    Args:
        engine: Engine of the migrated test database.

    Returns:
        The number of rows in users.
    """
    with session_scope(engine=engine) as session:
        return session.scalar(statement=select(func.count()).select_from(User))


def test_commits_when_the_route_returns(
    engine: Engine,
    session_client: TestClient,
) -> None:
    assert session_client.post(url="/save").status_code == 200
    assert _count_users(engine=engine) == 1


def test_rolls_back_when_the_route_raises(
    engine: Engine,
    session_client: TestClient,
) -> None:
    assert session_client.post(url="/save-then-fail").status_code == 409
    assert _count_users(engine=engine) == 0


def test_a_failed_commit_is_not_reported_as_success(
    engine: Engine,
    session_client: TestClient,
) -> None:
    session_client.post(url="/save")
    # The duplicate email is only detected by the flush at commit, after the route.
    assert session_client.post(url="/save").status_code == 500
    assert _count_users(engine=engine) == 1
