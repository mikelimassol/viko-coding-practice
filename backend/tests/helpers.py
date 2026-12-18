"""Values and builders shared by the backend tests."""

from typing import Any

from fastapi.testclient import TestClient

from services.models import Account

# Nothing listens on port 1, so any query fails at once instead of needing PostgreSQL.
UNUSED_DATABASE_URL = "postgresql+psycopg://unused:unused@127.0.0.1:1/unused"

ACCOUNT = Account(
    id=1,
    email="ada@example.com",
)

EMAIL = ACCOUNT.email

PASSWORD = "correct horse battery"


class FakeClock:
    """A clock that tests move by hand.

    Attributes:
        now: The time it reads, in seconds.
    """

    def __init__(self) -> None:
        """Start at an arbitrary time."""
        self.now = 1000.0

    def __call__(self) -> float:
        """Read the clock.

        Returns:
            The current fake time.
        """
        return self.now


def sign_up(
    client: TestClient,
    email: str = EMAIL,
) -> dict[str, Any]:
    """Create an account through the API, leaving the client signed in.

    Args:
        client: The client, which keeps the session cookie.
        email: The account's email.

    Returns:
        The account the API returned.
    """
    response = client.post(
        url="/api/auth/sign-up",
        json={"email": email, "password": PASSWORD},
    )
    assert response.status_code == 201, response.text
    account: dict[str, Any] = response.json()
    return account


def sign_in(
    client: TestClient,
    email: str = EMAIL,
    password: str = PASSWORD,
) -> int:
    """Try to sign in through the API.

    Args:
        client: The client, which keeps the session cookie on success.
        email: The email to try.
        password: The password to try.

    Returns:
        The response status.
    """
    return client.post(
        url="/api/auth/sign-in",
        json={"email": email, "password": password},
    ).status_code
