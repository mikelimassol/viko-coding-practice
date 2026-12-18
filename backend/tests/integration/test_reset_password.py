"""Password reset from the command line."""

from collections.abc import Callable

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import (
    Engine,
    func,
    select,
)

import cli
from api.dependencies import SESSION_COOKIE
from repositories.database import session_scope
from repositories.models import UserSession
from tests.helpers import (
    sign_in,
    sign_up,
)

NEW_PASSWORD = "a brand new password"


def _prompts(*answers: str) -> Callable[[str], str]:
    """Answer the CLI's password prompts in order.

    Args:
        *answers: What to type at each prompt.

    Returns:
        A stand-in for ``getpass``.
    """
    remaining = list(answers)
    return lambda _: remaining.pop(0)


def _reset(
    *answers: str,
    database_url: str,
    email: str,
) -> int:
    """Run ``reset-password`` against the test database.

    Args:
        database_url: The test database.
        email: The account to reset.
        *answers: What to type at each password prompt.

    Returns:
        The command's exit status.
    """
    return cli.main(
        argv=["reset-password", email],
        prompt=_prompts(*answers),
        database_url=database_url,
    )


def test_reset_sets_the_new_password_and_signs_out_everywhere(
    client: TestClient,
    engine: Engine,
    database_url: str,
    capsys: pytest.CaptureFixture[str],
) -> None:
    sign_up(client=client)
    status = _reset(
        NEW_PASSWORD,
        NEW_PASSWORD,
        database_url=database_url,
        email=" ADA@example.com",
    )
    assert status == 0
    assert "Password reset for" in capsys.readouterr().out
    with session_scope(engine=engine) as session:
        sessions = session.scalar(
            statement=select(func.count()).select_from(UserSession)
        )
    assert sessions == 0
    assert client.get(url="/api/auth/me").status_code == 401
    assert sign_in(client=client) == 401
    assert (
        sign_in(
            client=client,
            password=NEW_PASSWORD,
        )
        == 200
    )


@pytest.mark.parametrize(
    argnames=("email", "answers", "message"),
    argvalues=[
        ("ada@example.com", (NEW_PASSWORD, "something else"), "do not match"),
        ("ada@example.com", ("short", "short"), "not allowed"),
        ("nobody@example.com", (NEW_PASSWORD, NEW_PASSWORD), "No account"),
    ],
)
def test_reset_refuses_and_changes_nothing(
    client: TestClient,
    database_url: str,
    capsys: pytest.CaptureFixture[str],
    email: str,
    answers: tuple[str, str],
    message: str,
) -> None:
    sign_up(client=client)
    status = _reset(
        *answers,
        database_url=database_url,
        email=email,
    )
    assert status == 1
    assert message in capsys.readouterr().err
    assert client.get(url="/api/auth/me").status_code == 200
    assert client.cookies[SESSION_COOKIE]
