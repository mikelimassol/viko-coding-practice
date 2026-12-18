"""FastAPI dependencies shared by API routes."""

from collections.abc import Iterator
from typing import Annotated

from fastapi import (
    Depends,
    HTTPException,
    Request,
    Response,
    status,
)
from sqlalchemy import Engine
from sqlalchemy.orm import Session

from repositories.database import session_scope
from services import auth
from services.catalog import Catalog
from services.models import Account
from services.rate_limit import SlidingWindowLimiter
from services.sandbox import Sandbox

SESSION_COOKIE = "practice_session"


def get_session(request: Request) -> Iterator[Session]:
    """Provide a database session for one request.

    Args:
        request: Incoming request whose app state holds the engine.

    Yields:
        A session whose transaction commits after the route returns, or rolls back
        if it raises.
    """
    with session_scope(engine=request.app.state.engine) as session:
        yield session


# scope="function" commits before the response is sent, so a failed commit is
# reported to the client instead of after it has already seen a success.
DbSession = Annotated[
    Session,
    Depends(
        dependency=get_session,
        scope="function",
    ),
]


def get_current_user(request: Request) -> Account:
    """Find the signed-in user from the session cookie.

    Uses a short session of its own rather than ``DbSession``, so a route does not
    hold a database connection while it waits on slow work such as a sandbox run.

    Args:
        request: Incoming request, with the session cookie if the user signed in.

    Returns:
        The signed-in account.

    Raises:
        HTTPException: 401 if there is no cookie, or it is unknown or expired.
    """
    token = request.cookies.get(SESSION_COOKIE)
    account = None
    if token:
        with session_scope(engine=request.app.state.engine) as session:
            account = auth.account_for_token(
                session=session,
                token=token,
            )
    if account is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Sign in to continue.",
        )
    return account


CurrentUser = Annotated[Account, Depends(dependency=get_current_user)]


def get_sign_in_limiter(request: Request) -> SlidingWindowLimiter:
    """Provide the limiter for failed sign-ins per email.

    Args:
        request: Incoming request whose app state holds the limiter.

    Returns:
        The sign-in limiter.
    """
    limiter: SlidingWindowLimiter = request.app.state.sign_in_limiter
    return limiter


def get_allow_sign_up(request: Request) -> bool:
    """Say whether ALLOW_SIGNUP keeps sign-up open after the first account.

    Args:
        request: Incoming request whose app state holds the setting.

    Returns:
        True if ALLOW_SIGNUP is set.
    """
    allow_sign_up: bool = request.app.state.allow_sign_up
    return allow_sign_up


SignUpAllowed = Annotated[bool, Depends(dependency=get_allow_sign_up)]

SignInLimiter = Annotated[
    SlidingWindowLimiter,
    Depends(dependency=get_sign_in_limiter),
]


def get_catalog(request: Request) -> Catalog:
    """Provide the loaded exercises.

    Args:
        request: Incoming request whose app state holds the catalog.

    Returns:
        The catalog.
    """
    catalog: Catalog = request.app.state.catalog
    return catalog


def get_sandbox(request: Request) -> Sandbox:
    """Provide the code runner.

    Args:
        request: Incoming request whose app state holds the sandbox.

    Returns:
        The sandbox.
    """
    sandbox: Sandbox = request.app.state.sandbox
    return sandbox


def get_engine(request: Request) -> Engine:
    """Provide the database engine, for routes that must not hold a session.

    Args:
        request: Incoming request whose app state holds the engine.

    Returns:
        The engine.
    """
    engine: Engine = request.app.state.engine
    return engine


CatalogDep = Annotated[Catalog, Depends(dependency=get_catalog)]
SandboxDep = Annotated[Sandbox, Depends(dependency=get_sandbox)]
EngineDep = Annotated[Engine, Depends(dependency=get_engine)]


def set_session_cookie(
    response: Response,
    token: str,
) -> None:
    """Give the browser its session cookie.

    httpOnly keeps it from page scripts; SameSite=Lax keeps other sites from sending
    it with their requests. It is not Secure, because the app is served over plain
    HTTP on localhost.

    Args:
        response: The response to set the cookie on.
        token: The session token.
    """
    response.set_cookie(
        key=SESSION_COOKIE,
        value=token,
        max_age=int(auth.SESSION_LIFETIME.total_seconds()),
        path="/",
        httponly=True,
        samesite="lax",
    )


def clear_session_cookie(response: Response) -> None:
    """Tell the browser to forget its session cookie.

    Args:
        response: The response to clear the cookie on.
    """
    response.delete_cookie(
        key=SESSION_COOKIE,
        path="/",
        httponly=True,
        samesite="lax",
    )
