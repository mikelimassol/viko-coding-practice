"""HTTP contract of the auth routes that needs no database: who may call the API,
what sign-up accepts, the failed sign-in limit and the session cookie."""

import pytest
from fastapi import (
    APIRouter,
    FastAPI,
)
from fastapi.routing import APIRoute
from fastapi.testclient import TestClient

from api import build_router
from api.dependencies import (
    SESSION_COOKIE,
    get_current_user,
)
from services.rate_limit import SlidingWindowLimiter

PUBLIC_PREFIXES = (
    "/api/health",
    "/api/auth/",
)


def _dependency_calls(route: APIRoute) -> set[object]:
    """Collect every dependency a route runs, however deeply it is nested.

    Args:
        route: The route.

    Returns:
        The dependency callables.
    """
    calls: set[object] = set()
    pending = list(route.dependant.dependencies)
    while pending:
        dependant = pending.pop()
        calls.add(dependant.call)
        pending.extend(dependant.dependencies)
    return calls


def test_every_api_route_outside_health_and_auth_needs_a_signed_in_user(
    app: FastAPI,
) -> None:
    for route in app.routes:
        if (
            isinstance(route, APIRoute)
            and route.path.startswith("/api/")
            and route.include_in_schema
            and not route.path.startswith(PUBLIC_PREFIXES)
        ):
            assert get_current_user in _dependency_calls(route=route), route.path


def test_a_protected_feature_refuses_requests_without_a_session() -> None:
    feature_router = APIRouter()

    @feature_router.get(path="/private")
    def private() -> dict[str, bool]:
        return {"seen": True}

    app = FastAPI()
    app.state.engine = None
    app.include_router(
        router=build_router(
            public=(),
            protected=(feature_router,),
        )
    )
    with TestClient(app=app) as client:
        response = client.get(url="/api/private")
    assert response.status_code == 401
    assert response.json() == {"detail": "Sign in to continue."}


def test_me_needs_a_signed_in_user(client: TestClient) -> None:
    response = client.get(url="/api/auth/me")
    assert response.status_code == 401
    assert response.json() == {"detail": "Sign in to continue."}


def test_me_returns_the_signed_in_account(
    client: TestClient,
    signed_in: None,
) -> None:
    response = client.get(url="/api/auth/me")
    assert response.status_code == 200
    assert response.json() == {
        "id": 1,
        "email": "ada@example.com",
    }


@pytest.mark.parametrize(
    argnames="body",
    argvalues=[
        {"email": "ada@example.com", "password": "short"},
        {"email": "ada@example.com", "password": "x" * 129},
        {"email": "not-an-email", "password": "long enough"},
        {"email": "ada@example.com"},
        {"password": "long enough"},
    ],
)
def test_sign_up_rejects_invalid_details(
    client: TestClient,
    body: dict[str, str],
) -> None:
    response = client.post(
        url="/api/auth/sign-up",
        json=body,
    )
    assert response.status_code == 422


def test_sign_out_without_a_session_clears_the_cookie(client: TestClient) -> None:
    response = client.post(url="/api/auth/sign-out")
    assert response.status_code == 204
    cookie = response.headers["set-cookie"]
    assert cookie.startswith(f"{SESSION_COOKIE}=")
    assert "Max-Age=0" in cookie


@pytest.mark.parametrize(
    argnames=("retry_after", "message"),
    argvalues=[
        (30, "Try again in 1 minute."),
        (61, "Try again in 2 minutes."),
        (900, "Try again in 15 minutes."),
    ],
)
def test_sign_in_is_refused_after_too_many_failures_for_the_email(
    app: FastAPI,
    client: TestClient,
    retry_after: int,
    message: str,
) -> None:
    limiter = SlidingWindowLimiter(
        limit=1,
        window=retry_after,
    )
    limiter.acquire(key="ada@example.com")
    app.state.sign_in_limiter = limiter
    response = client.post(
        url="/api/auth/sign-in",
        json={"email": " ADA@example.com", "password": "anything"},
    )
    assert response.status_code == 429
    assert response.json() == {"detail": f"Too many failed sign-ins. {message}"}
    assert int(response.headers["retry-after"]) == retry_after
