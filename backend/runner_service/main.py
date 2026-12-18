"""Create the runner service."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from functools import partial
from os import environ

import docker
from fastapi import (
    FastAPI,
    Request,
    Response,
    status,
)
from fastapi.concurrency import run_in_threadpool

from exceptions import (
    RunnerBusyError,
    RunnerUnavailableError,
)
from runner_service.docker_sandbox import DockerSandbox
from runner_service.routes import router
from runner_service.schemas import RunFailure

# How long one Docker call may go unanswered. Waiting for a container to finish has
# its own timeout, the run's wall clock.
DOCKER_TIMEOUT_SECONDS = 10


async def _run_failed(
    request: Request,
    error: Exception,
) -> Response:
    """Answer 503 with the reason.

    Args:
        request: The failed request.
        error: Why the payload could not be run.

    Returns:
        The response.
    """
    reason = error.reason if isinstance(error, RunnerUnavailableError) else None
    return Response(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content=RunFailure(reason=reason).model_dump_json(),
        media_type="application/json",
    )


@asynccontextmanager
async def _lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Clean up after an earlier process that crashed.

    Args:
        app: The service, whose state holds the sandbox.

    Yields:
        Control to FastAPI while the service runs.
    """
    await run_in_threadpool(app.state.sandbox.remove_leftovers)
    yield


def create_app() -> FastAPI:
    """Create the service.

    Returns:
        The service.

    Raises:
        KeyError: If ``RUNNER_OWNER`` is not set.
    """
    sandbox = DockerSandbox(
        client_factory=partial(
            docker.from_env,
            timeout=DOCKER_TIMEOUT_SECONDS,
        ),
        owner=environ["RUNNER_OWNER"],
    )
    app = FastAPI(
        openapi_url=None,
        lifespan=_lifespan,
        exception_handlers={
            RunnerBusyError: _run_failed,
            RunnerUnavailableError: _run_failed,
        },
    )
    app.state.sandbox = sandbox
    app.include_router(router=router)
    return app
