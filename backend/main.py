"""Create the coding practice API and serve the exported frontend."""

import json
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from os import environ
from pathlib import Path

from fastapi import (
    FastAPI,
    HTTPException,
    Request,
    Response,
    status,
)
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from api import router as api_router
from repositories.database import create_db_engine
from services.catalog import load_catalog
from services.course import load_course
from services.rate_limit import SlidingWindowLimiter
from services.remote_sandbox import RemoteSandbox
from services.tutor import read_settings

# Failed sign-ins allowed per email in any window (PLAN.md §10).
SIGN_IN_FAILURE_LIMIT = 10
SIGN_IN_FAILURE_WINDOW_SECONDS = 15 * 60

# The runner service in compose.yaml.
DEFAULT_RUNNER_URL = "http://runner:8000"

EXERCISES_DIR = Path(__file__).resolve().parent.parent / "exercises"
FRONTEND_EXPORT = Path(__file__).resolve().parent.parent / "frontend" / "out"


async def _api_not_found(path: str = "") -> None:
    """Answer unknown API paths with JSON instead of the frontend's 404 page.

    Args:
        path: Unmatched path below /api.

    Raises:
        HTTPException: Always, with status 404.
    """
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"No API route for /api/{path}",
    )


async def _invalid_request(
    request: Request,
    error: RequestValidationError,
) -> Response:
    """Answer an invalid request without repeating what was sent.

    FastAPI's own handler echoes the rejected input, which can be large, can be a
    password, and can hold a lone surrogate that fails to encode.

    Args:
        request: The invalid request.
        error: What was wrong with it.

    Returns:
        A 422 with the location, message and type of each problem.
    """
    return Response(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        # json.dumps escapes everything outside ASCII, so this always encodes.
        content=json.dumps(
            {
                "detail": [
                    {key: problem[key] for key in ("loc", "msg", "type")}
                    for problem in error.errors()
                ]
            }
        ),
        media_type="application/json",
    )


@asynccontextmanager
async def _lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Dispose of the database engine when the app shuts down.

    Args:
        app: App whose state holds the engine.

    Yields:
        Control to FastAPI while the app serves requests.
    """
    try:
        yield
    finally:
        app.state.engine.dispose()


def create_app(
    frontend_export: Path = FRONTEND_EXPORT,
    database_url: str | None = None,
    exercises_dir: Path = EXERCISES_DIR,
) -> FastAPI:
    """Create the app. Schema migrations run before this, in the container entrypoint.

    Set ``CORS_ORIGINS`` (comma-separated) to let a frontend dev server on another
    origin call the API. Docker leaves it unset: the frontend is served same-origin.
    Set ``ALLOW_SIGNUP=true`` to keep sign-up open after the first account exists.
    ``RUNNER_URL`` is the runner service's address, by default its one in compose.
    ``LLM_API_KEY``, ``LLM_MODEL`` and ``LLM_BASE_URL`` configure the AI tutor.

    Args:
        frontend_export: Directory containing the static frontend export.
        database_url: SQLAlchemy URL of the application database. Defaults to the
            ``DATABASE_URL`` environment variable. The engine connects lazily.
        exercises_dir: Directory of exercise folders, loaded and validated now.

    Returns:
        The configured FastAPI application.

    Raises:
        KeyError: If no database URL is given and ``DATABASE_URL`` is not set.
        ValueError: If ``CORS_ORIGINS`` contains "*".
        RuntimeError: If ``frontend_export`` does not exist.
        CatalogError: If an exercise folder, the course or one of its lessons is
            invalid.
    """
    app = FastAPI(
        title="Viko Coding Practice",
        docs_url="/api/docs",
        redoc_url=None,
        openapi_url="/api/openapi.json",
        lifespan=_lifespan,
        exception_handlers={RequestValidationError: _invalid_request},
    )
    app.state.engine = create_db_engine(
        database_url=database_url or environ["DATABASE_URL"]
    )
    app.state.catalog = load_catalog(root=exercises_dir)
    app.state.course = load_course(
        root=exercises_dir,
        catalog=app.state.catalog,
    )
    # Lazy: nothing connects to the runner service until the first check or run.
    app.state.sandbox = RemoteSandbox(
        url=environ.get(
            key="RUNNER_URL",
            default=DEFAULT_RUNNER_URL,
        )
    )
    app.state.tutor_settings = read_settings(environment=environ)
    app.state.allow_sign_up = (
        environ.get(
            key="ALLOW_SIGNUP",
            default="",
        ).lower()
        == "true"
    )
    app.state.sign_in_limiter = SlidingWindowLimiter(
        limit=SIGN_IN_FAILURE_LIMIT,
        window=SIGN_IN_FAILURE_WINDOW_SECONDS,
    )

    if cors_origins := environ.get("CORS_ORIGINS"):
        origins = [origin.strip() for origin in cors_origins.split(sep=",")]
        if "*" in origins:
            # Credentials are allowed, so "*" would let any site use a signed-in
            # user's session.
            raise ValueError("CORS_ORIGINS must list origins, not '*'")
        app.add_middleware(
            CORSMiddleware,
            allow_origins=origins,
            # The dev server sends the session cookie with its API calls.
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )

    # Order matters: API routers, then the /api catch-all, then the frontend mount.
    # The catch-all also answers a known path with the wrong method, so that is a 404.
    app.include_router(router=api_router)
    for path in ("/api", "/api/{path:path}"):
        app.add_api_route(
            path=path,
            endpoint=_api_not_found,
            methods=["GET", "HEAD", "POST", "PUT", "PATCH", "DELETE"],
            include_in_schema=False,
        )
    app.mount(
        path="/",
        app=StaticFiles(
            directory=frontend_export,
            html=True,
        ),
        name="frontend",
    )
    return app
