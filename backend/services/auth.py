"""Sign up, sign in and out, reset passwords, and find the user behind a cookie."""

import hashlib
import secrets
from datetime import (
    UTC,
    datetime,
    timedelta,
)

from pwdlib import PasswordHash
from sqlalchemy.orm import Session

from exceptions import (
    EmailTakenError,
    InvalidCredentialsError,
    InvalidPasswordError,
    SignUpClosedError,
    UserNotFoundError,
)
from repositories.models import User
from repositories.session import (
    create_session,
    delete_expired_sessions,
    delete_session,
    delete_user_sessions,
    get_user_by_token_hash,
)
from repositories.user import (
    any_user_exists,
    create_user,
    get_user_by_email,
    lock_sign_up,
    set_password_hash,
)
from services.models import (
    Account,
    SignedIn,
)

SESSION_LIFETIME = timedelta(days=30)
MIN_PASSWORD_LENGTH = 8
# Argon2 hashes any length, but a cap stops huge passwords from tying up the server.
MAX_PASSWORD_LENGTH = 128

_password_hash = PasswordHash.recommended()
# Checked against when the email is unknown, so a wrong email takes as long to reject
# as a wrong password and response times do not reveal who has an account.
_DUMMY_HASH = _password_hash.hash(password="not the password of any account")


def normalize_email(email: str) -> str:
    """Spell an email the way it is stored, so sign-in ignores case and spaces.

    Args:
        email: The address as the user typed it.

    Returns:
        The address trimmed and in lowercase.
    """
    return email.strip().lower()


def check_password(password: str) -> None:
    """Check that a new password has an allowed length.

    The API checks the same bounds in its request schema; the CLI relies on this.

    Args:
        password: The new password.

    Raises:
        InvalidPasswordError: If it is shorter than 8 or longer than 128 characters.
    """
    if not MIN_PASSWORD_LENGTH <= len(password) <= MAX_PASSWORD_LENGTH:
        raise InvalidPasswordError(
            f"Use {MIN_PASSWORD_LENGTH} to {MAX_PASSWORD_LENGTH} characters."
        )


def is_sign_up_open(
    session: Session,
    allow_sign_up: bool,
) -> bool:
    """Tell whether a new account may be created.

    Args:
        session: Session to query with.
        allow_sign_up: Whether ALLOW_SIGNUP is set, which keeps sign-up open.

    Returns:
        True while no account exists, or always when ``allow_sign_up`` is set.
    """
    return allow_sign_up or not any_user_exists(session=session)


def sign_up(
    session: Session,
    email: str,
    password: str,
    allow_sign_up: bool,
    old_token: str | None = None,
) -> SignedIn:
    """Create an account and sign it in.

    Args:
        session: Session whose transaction the new rows join. It must commit or
            roll back soon, because it holds the sign-up lock until then.
        email: Sign-in address, in any case.
        password: The new password.
        allow_sign_up: Whether ALLOW_SIGNUP is set, which keeps sign-up open.
        old_token: The browser's previous session cookie, which is ended.

    Returns:
        The new account and its session token.

    Raises:
        InvalidPasswordError: If the password has a length that is not allowed.
        SignUpClosedError: If an account exists and ``allow_sign_up`` is not set.
        EmailTakenError: If an account already uses this email.
    """
    check_password(password=password)
    email = normalize_email(email=email)
    # Held until the transaction ends, so two first sign-ups cannot both find the
    # users table empty.
    lock_sign_up(session=session)
    if not is_sign_up_open(
        session=session,
        allow_sign_up=allow_sign_up,
    ):
        raise SignUpClosedError()
    # Safe without catching the unique constraint: every sign-up waits on the lock.
    if (
        get_user_by_email(
            session=session,
            email=email,
        )
        is not None
    ):
        raise EmailTakenError(email)
    user = create_user(
        session=session,
        email=email,
        password_hash=_password_hash.hash(password=password),
    )
    return _start_session(
        session=session,
        user=user,
        old_token=old_token,
    )


def sign_in(
    session: Session,
    email: str,
    password: str,
    old_token: str | None = None,
) -> SignedIn:
    """Check an email and password and start a session.

    Args:
        session: Session whose transaction the new session joins.
        email: Sign-in address, in any case.
        password: The password to check.
        old_token: The browser's previous session cookie, which is ended.

    Returns:
        The account and its new session token.

    Raises:
        InvalidCredentialsError: If no account has this email and password.
    """
    user = get_user_by_email(
        session=session,
        email=normalize_email(email=email),
    )
    valid = _password_hash.verify(
        password=password,
        hash=user.password_hash if user else _DUMMY_HASH,
    )
    if user is None or not valid:
        raise InvalidCredentialsError()
    delete_expired_sessions(
        session=session,
        user_id=user.id,
        now=_now(),
    )
    return _start_session(
        session=session,
        user=user,
        old_token=old_token,
    )


def account_for_token(
    session: Session,
    token: str,
) -> Account | None:
    """Find who a session cookie belongs to.

    Args:
        session: Session to query with.
        token: The session cookie's value.

    Returns:
        The signed-in account, or None if the token is unknown or has expired.
    """
    user = get_user_by_token_hash(
        session=session,
        token_hash=_hash_token(token=token),
        now=_now(),
    )
    return _account(user=user) if user else None


def sign_out(
    session: Session,
    token: str,
) -> None:
    """End the session a cookie belongs to, if it still exists.

    Args:
        session: Session whose transaction the delete joins.
        token: The session cookie's value.
    """
    delete_session(
        session=session,
        token_hash=_hash_token(token=token),
    )


def reset_password(
    session: Session,
    email: str,
    password: str,
) -> None:
    """Set a new password for an account and sign it out everywhere.

    Args:
        session: Session whose transaction the changes join.
        email: The account's sign-in address, in any case.
        password: The new password.

    Raises:
        InvalidPasswordError: If the new password has a length that is not allowed.
        UserNotFoundError: If no account has this email.
    """
    check_password(password=password)
    email = normalize_email(email=email)
    user = get_user_by_email(
        session=session,
        email=email,
    )
    if user is None:
        raise UserNotFoundError(email)
    set_password_hash(
        session=session,
        user_id=user.id,
        password_hash=_password_hash.hash(password=password),
    )
    delete_user_sessions(
        session=session,
        user_id=user.id,
    )


def _start_session(
    session: Session,
    user: User,
    old_token: str | None,
) -> SignedIn:
    """Replace the browser's previous session, if any, with a new one for a user.

    Args:
        session: Session whose transaction the changes join.
        user: The user signing in.
        old_token: The browser's previous session cookie, if it sent one.

    Returns:
        The account and the token for its cookie.
    """
    if old_token:
        sign_out(
            session=session,
            token=old_token,
        )
    token = secrets.token_urlsafe(nbytes=32)
    create_session(
        session=session,
        user_id=user.id,
        token_hash=_hash_token(token=token),
        expires_at=_now() + SESSION_LIFETIME,
    )
    return SignedIn(
        account=_account(user=user),
        token=token,
    )


def _hash_token(token: str) -> str:
    """Hash a session token for storage and lookup.

    A fast hash is enough: the token is 256 random bits, so it cannot be guessed.

    Args:
        token: The session cookie's value.

    Returns:
        The token's SHA-256 hex digest.
    """
    return hashlib.sha256(data=token.encode()).hexdigest()


def _account(user: User) -> Account:
    """Describe a user for the API.

    Args:
        user: The user row.

    Returns:
        The user's id and email.
    """
    return Account(
        id=user.id,
        email=user.email,
    )


def _now() -> datetime:
    """Read the clock.

    Returns:
        The current time, in UTC.
    """
    return datetime.now(tz=UTC)
