"""Sign-up closes once the first account exists, unless ALLOW_SIGNUP is set."""

from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from fastapi.testclient import TestClient
from sqlalchemy import (
    Engine,
    func,
    select,
)

from exceptions import SignUpClosedError
from repositories.database import session_scope
from repositories.models import User
from services import auth
from tests.helpers import (
    PASSWORD,
    sign_up,
)

RACERS = 8


def _count_users(engine: Engine) -> int | None:
    """Count the saved users from a separate session.

    Args:
        engine: Engine of the migrated test database.

    Returns:
        The number of rows in users.
    """
    with session_scope(engine=engine) as session:
        return session.scalar(statement=select(func.count()).select_from(User))


def test_sign_up_is_open_until_the_first_account_exists(client: TestClient) -> None:
    assert client.get(url="/api/auth/status").json() == {"signupOpen": True}
    sign_up(client=client)
    assert client.get(url="/api/auth/status").json() == {"signupOpen": False}


def test_a_second_sign_up_is_refused(client: TestClient) -> None:
    sign_up(client=client)
    response = client.post(
        url="/api/auth/sign-up",
        json={"email": "grace@example.com", "password": PASSWORD},
    )
    assert response.status_code == 403
    assert response.json() == {"detail": "Sign-up is closed."}


def test_allow_signup_keeps_sign_up_open(
    open_client: TestClient,
    engine: Engine,
) -> None:
    sign_up(client=open_client)
    assert open_client.get(url="/api/auth/status").json() == {"signupOpen": True}
    sign_up(
        client=open_client,
        email="grace@example.com",
    )
    assert _count_users(engine=engine) == 2


def test_only_one_of_several_simultaneous_first_sign_ups_succeeds(
    engine: Engine,
) -> None:
    # Every racer starts at once, so without the lock several would find the users
    # table empty.
    start = Barrier(parties=RACERS)

    def race(index: int) -> str:
        """Sign up as one racer once every racer is ready.

        Args:
            index: The racer's number, which makes its email unique.

        Returns:
            "signed up", or "closed" if another racer was first.
        """
        start.wait()
        try:
            with session_scope(engine=engine) as session:
                auth.sign_up(
                    session=session,
                    email=f"racer{index}@example.com",
                    password=PASSWORD,
                    allow_sign_up=False,
                )
        except SignUpClosedError:
            return "closed"
        return "signed up"

    with ThreadPoolExecutor(max_workers=RACERS) as pool:
        outcomes = list(
            pool.map(
                race,
                range(RACERS),
            )
        )

    assert sorted(outcomes) == ["closed"] * (RACERS - 1) + ["signed up"]
    assert _count_users(engine=engine) == 1
