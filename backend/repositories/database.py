"""Create the PostgreSQL engine, open sessions and check the connection."""

from collections.abc import Iterator
from contextlib import contextmanager
from datetime import datetime

from sqlalchemy import (
    Engine,
    create_engine,
    func,
    select,
)
from sqlalchemy.exc import (
    OperationalError,
    TimeoutError as PoolTimeoutError,
)
from sqlalchemy.orm import Session

from exceptions import DatabaseUnavailableError

# Shorter than the container health check's timeout, so the API can still answer 503.
CONNECT_TIMEOUT_SECONDS = 2


def create_db_engine(database_url: str) -> Engine:
    """Create an engine for the application database.

    The engine connects lazily, so creating it does not require the database to be up.

    Args:
        database_url: SQLAlchemy URL, such as
            ``postgresql+psycopg://user:password@db:5432/practice``.

    Returns:
        An engine that checks pooled connections before reusing them.
    """
    return create_engine(
        url=database_url,
        pool_pre_ping=True,
        connect_args={"connect_timeout": CONNECT_TIMEOUT_SECONDS},
    )


@contextmanager
def session_scope(engine: Engine) -> Iterator[Session]:
    """Open a session for one transaction.

    Args:
        engine: Engine connected to the application database.

    Yields:
        The session. The transaction commits on normal exit or rolls back on an
        exception. The session closes in either case.
    """
    with Session(bind=engine) as session, session.begin():
        yield session


def current_time(session: Session) -> datetime:
    """Read the database's clock, which also stamps the stored rows.

    Args:
        session: Session to query with.

    Returns:
        When the session's transaction started, with a time zone.
    """
    return session.execute(statement=select(func.now())).scalar_one()


def ping(session: Session) -> None:
    """Check that the database answers a query.

    Args:
        session: Database session to query with.

    Raises:
        DatabaseUnavailableError: If the database cannot be reached, or no pooled
            connection is free.
    """
    try:
        session.execute(statement=select(1))
    except (OperationalError, PoolTimeoutError) as error:
        raise DatabaseUnavailableError("The database did not answer") from error
