"""Sign up, sign in and out against PostgreSQL, through the HTTP API."""

from datetime import (
    UTC,
    datetime,
    timedelta,
)

from fastapi.testclient import TestClient
from sqlalchemy import (
    Engine,
    select,
    update,
)

from api.dependencies import SESSION_COOKIE
from main import SIGN_IN_FAILURE_LIMIT
from repositories.database import session_scope
from repositories.models import (
    User,
    UserSession,
)
from tests.helpers import (
    PASSWORD,
    sign_in,
    sign_up,
)


def _token_hashes(engine: Engine) -> list[str]:
    """Read every stored session's token hash.

    Args:
        engine: The test database.

    Returns:
        The hashes.
    """
    with session_scope(engine=engine) as session:
        return list(session.scalars(statement=select(UserSession.token_hash)))


def test_sign_up_signs_in_with_a_normalized_email(client: TestClient) -> None:
    account = sign_up(
        client=client,
        email=" Ada@Example.com ",
    )
    assert account["email"] == "ada@example.com"
    assert client.get(url="/api/auth/me").json() == account


def test_session_cookie_is_http_only_lax_and_lasts_30_days(
    client: TestClient,
) -> None:
    response = client.post(
        url="/api/auth/sign-up",
        json={"email": "ada@example.com", "password": PASSWORD},
    )
    cookie = response.headers["set-cookie"]
    assert cookie.startswith(f"{SESSION_COOKIE}=")
    assert "HttpOnly" in cookie
    assert "SameSite=lax" in cookie
    assert "Path=/" in cookie
    assert f"Max-Age={30 * 24 * 3600}" in cookie
    assert "Secure" not in cookie


def test_password_and_token_are_stored_hashed(
    client: TestClient,
    engine: Engine,
) -> None:
    sign_up(client=client)
    token = client.cookies[SESSION_COOKIE]
    with session_scope(engine=engine) as session:
        user = session.scalars(statement=select(User)).one()
        assert user.password_hash is not None
        assert user.password_hash.startswith("$argon2")
        assert PASSWORD not in user.password_hash
    [token_hash] = _token_hashes(engine=engine)
    assert token_hash != token
    assert len(token_hash) == 64


def test_email_can_only_sign_up_once_whatever_its_case(
    open_client: TestClient,
) -> None:
    client = open_client
    sign_up(client=client)
    response = client.post(
        url="/api/auth/sign-up",
        json={"email": "ADA@example.com", "password": PASSWORD},
    )
    assert response.status_code == 409


def test_sign_out_ends_the_session(client: TestClient) -> None:
    sign_up(client=client)
    token = client.cookies[SESSION_COOKIE]
    assert client.post(url="/api/auth/sign-out").status_code == 204
    assert client.get(url="/api/auth/me").status_code == 401
    # The old cookie no longer works, even if the browser kept it.
    client.cookies[SESSION_COOKIE] = token
    assert client.get(url="/api/auth/me").status_code == 401


def test_sign_in_with_the_right_password(client: TestClient) -> None:
    account = sign_up(client=client)
    client.post(url="/api/auth/sign-out")
    assert (
        sign_in(
            client=client,
            email="ADA@example.com ",
        )
        == 200
    )
    assert client.get(url="/api/auth/me").json() == account


def test_signing_in_again_ends_the_old_session(
    client: TestClient,
    engine: Engine,
) -> None:
    sign_up(client=client)
    old_token = client.cookies[SESSION_COOKIE]
    assert sign_in(client=client) == 200
    assert len(_token_hashes(engine=engine)) == 1
    client.cookies.clear()
    client.cookies[SESSION_COOKIE] = old_token
    assert client.get(url="/api/auth/me").status_code == 401


def test_sign_in_rejects_a_wrong_password_or_unknown_email(client: TestClient) -> None:
    sign_up(client=client)
    client.post(url="/api/auth/sign-out")
    for email, password in (
        ("ada@example.com", "wrong password"),
        ("nobody@example.com", PASSWORD),
    ):
        response = client.post(
            url="/api/auth/sign-in",
            json={"email": email, "password": password},
        )
        assert response.status_code == 401
        assert response.json() == {"detail": "The email or password is not right."}
        assert SESSION_COOKIE not in response.cookies


def test_only_failed_sign_ins_count_against_an_email(client: TestClient) -> None:
    sign_up(client=client)
    for _ in range(SIGN_IN_FAILURE_LIMIT + 2):
        assert sign_in(client=client) == 200
    for _ in range(SIGN_IN_FAILURE_LIMIT):
        assert (
            sign_in(
                client=client,
                password="wrong password",
            )
            == 401
        )
    assert sign_in(client=client) == 429


def test_expired_session_is_rejected_and_tidied_at_next_sign_in(
    client: TestClient,
    engine: Engine,
) -> None:
    sign_up(client=client)
    with session_scope(engine=engine) as session:
        session.execute(
            statement=update(table=UserSession).values(
                expires_at=datetime.now(tz=UTC) - timedelta(seconds=1)
            )
        )
    assert client.get(url="/api/auth/me").status_code == 401
    assert sign_in(client=client) == 200
    assert len(_token_hashes(engine=engine)) == 1
