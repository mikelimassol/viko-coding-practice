"""Sign up, sign in, sign out and say who is signed in."""

import math

from fastapi import (
    APIRouter,
    HTTPException,
    Request,
    Response,
    status,
)

from api.dependencies import (
    SESSION_COOKIE,
    CurrentUser,
    DbSession,
    SignInLimiter,
    SignUpAllowed,
    clear_session_cookie,
    set_session_cookie,
)
from api.schemas import (
    AccountResponse,
    AuthStatusResponse,
    SignInRequest,
    SignUpRequest,
)
from exceptions import (
    EmailTakenError,
    InvalidCredentialsError,
    RateLimitedError,
    SignUpClosedError,
)
from services import auth
from services.models import SignedIn

router = APIRouter(prefix="/auth")


@router.get(path="/status")
def auth_status(
    session: DbSession,
    allow_sign_up: SignUpAllowed,
) -> AuthStatusResponse:
    """Say whether a new account may be created.

    Args:
        session: Request-scoped database session.
        allow_sign_up: Whether ALLOW_SIGNUP is set.

    Returns:
        Whether sign-up is open.
    """
    return AuthStatusResponse(
        signup_open=auth.is_sign_up_open(
            session=session,
            allow_sign_up=allow_sign_up,
        )
    )


@router.post(
    path="/sign-up",
    status_code=status.HTTP_201_CREATED,
)
def sign_up(
    body: SignUpRequest,
    session: DbSession,
    allow_sign_up: SignUpAllowed,
    request: Request,
    response: Response,
) -> AccountResponse:
    """Create an account and sign it in.

    Args:
        body: Email and password.
        session: Request-scoped database session.
        allow_sign_up: Whether ALLOW_SIGNUP is set.
        request: The HTTP request, with the old session cookie if there is one.
        response: The response, which gets the session cookie.

    Returns:
        The new account.

    Raises:
        HTTPException: 403 if sign-up is closed, 409 if the email is taken.
    """
    try:
        signed_in = auth.sign_up(
            session=session,
            email=body.email,
            password=body.password,
            allow_sign_up=allow_sign_up,
            old_token=request.cookies.get(SESSION_COOKIE),
        )
    except SignUpClosedError as error:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Sign-up is closed.",
        ) from error
    except EmailTakenError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists. Sign in instead.",
        ) from error
    return _start(
        signed_in=signed_in,
        response=response,
    )


@router.post(path="/sign-in")
def sign_in(
    body: SignInRequest,
    session: DbSession,
    limiter: SignInLimiter,
    request: Request,
    response: Response,
) -> AccountResponse:
    """Check an email and password and sign the user in.

    Each email may fail only so many times in a window, so its password cannot be
    guessed quickly. Successful sign-ins do not count against it.

    Args:
        body: Email and password.
        session: Request-scoped database session.
        limiter: Limits failed sign-ins per email.
        request: The HTTP request, with the old session cookie if there is one.
        response: The response, which gets the session cookie.

    Returns:
        The signed-in account.

    Raises:
        HTTPException: 401 if the email and password do not match an account, 429
            after too many failures for the email.
    """
    failures_key = auth.normalize_email(email=body.email)
    # Reserved before the slow password check, so parallel guesses cannot all slip
    # in, and given back if the password is right.
    try:
        reservation = limiter.acquire(key=failures_key)
    except RateLimitedError as error:
        raise _too_many_failures(error=error) from error
    try:
        signed_in = auth.sign_in(
            session=session,
            email=body.email,
            password=body.password,
            old_token=request.cookies.get(SESSION_COOKIE),
        )
    except InvalidCredentialsError as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="The email or password is not right.",
        ) from error
    limiter.release(
        key=failures_key,
        reservation=reservation,
    )
    return _start(
        signed_in=signed_in,
        response=response,
    )


@router.post(
    path="/sign-out",
    status_code=status.HTTP_204_NO_CONTENT,
)
def sign_out(
    session: DbSession,
    request: Request,
    response: Response,
) -> None:
    """End the session, if any, and clear its cookie. Safe to repeat.

    Args:
        session: Request-scoped database session.
        request: The HTTP request, with the session cookie if signed in.
        response: The response, which clears the cookie.
    """
    if token := request.cookies.get(SESSION_COOKIE):
        auth.sign_out(
            session=session,
            token=token,
        )
    clear_session_cookie(response=response)


@router.get(path="/me")
def me(user: CurrentUser) -> AccountResponse:
    """Say who is signed in.

    Args:
        user: The signed-in user.

    Returns:
        The signed-in account.

    Raises:
        HTTPException: 401 if not signed in.
    """
    return AccountResponse.model_validate(
        obj=user,
        from_attributes=True,
    )


def _start(
    signed_in: SignedIn,
    response: Response,
) -> AccountResponse:
    """Give the browser the new session's cookie.

    Args:
        signed_in: The account and its new session token.
        response: The response, which gets the cookie.

    Returns:
        The signed-in account.
    """
    set_session_cookie(
        response=response,
        token=signed_in.token,
    )
    return AccountResponse.model_validate(
        obj=signed_in.account,
        from_attributes=True,
    )


def _too_many_failures(error: RateLimitedError) -> HTTPException:
    """Describe a refused sign-in, saying how long to wait.

    Args:
        error: The limiter's refusal.

    Returns:
        A 429 with a Retry-After header, for the route to raise.
    """
    minutes = math.ceil(error.retry_after / 60)
    return HTTPException(
        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
        detail=(
            "Too many failed sign-ins. "
            f"Try again in {minutes} minute{'' if minutes == 1 else 's'}."
        ),
        headers={"Retry-After": str(error.retry_after)},
    )
