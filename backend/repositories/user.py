"""Read and write rows in the users table."""

from sqlalchemy import (
    exists,
    select,
    text,
    update,
)
from sqlalchemy.orm import Session

from repositories.models import User

# Any fixed number works, as long as nothing else in the app takes the same lock.
SIGN_UP_LOCK_KEY = 4_200_301


def lock_sign_up(session: Session) -> None:
    """Make concurrent sign-ups wait for each other until their transactions end.

    The lock is held until the transaction commits or rolls back, so two first
    sign-ups cannot both see an empty users table.

    Args:
        session: Session whose transaction takes the lock.
    """
    # Raw SQL because advisory locks are PostgreSQL-specific and SQLAlchemy has no
    # construct for them.
    session.execute(
        statement=text(text="SELECT pg_advisory_xact_lock(:key)"),
        params={"key": SIGN_UP_LOCK_KEY},
    )


def any_user_exists(session: Session) -> bool:
    """Tell whether anyone has signed up yet.

    Args:
        session: Session to query with.

    Returns:
        True if the users table has a row.
    """
    return bool(session.scalar(statement=select(exists().select_from(User))))


def create_user(
    session: Session,
    email: str,
    password_hash: str,
) -> User:
    """Insert a user and flush it, loading its generated id and created_at.

    Args:
        session: Session whose transaction the insert joins.
        email: Unique sign-in address, already trimmed and lowercase.
        password_hash: Encoded Argon2 hash of the password.

    Returns:
        The persisted user, including its id and created_at.

    Raises:
        sqlalchemy.exc.IntegrityError: If a user with the same email already exists.
    """
    user = User(
        email=email,
        password_hash=password_hash,
    )
    session.add(instance=user)
    session.flush()
    return user


def get_user_by_email(
    session: Session,
    email: str,
) -> User | None:
    """Find a user by exact email.

    Args:
        session: Session to query with.
        email: Sign-in address to look up, already trimmed and lowercase.

    Returns:
        The matching user, or None if there is none.
    """
    return session.scalars(
        statement=select(User).where(User.email == email)
    ).one_or_none()


def set_password_hash(
    session: Session,
    user_id: int,
    password_hash: str,
) -> None:
    """Replace a user's password hash.

    Args:
        session: Session whose transaction the update joins.
        user_id: The user to update.
        password_hash: Encoded Argon2 hash of the new password.
    """
    session.execute(
        statement=update(table=User)
        .where(User.id == user_id)
        .values(password_hash=password_hash)
    )
