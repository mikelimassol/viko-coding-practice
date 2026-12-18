"""The service's two routes. Neither takes a container setting."""

from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    Request,
)

from runner_service.schemas import RunRequest
from services.models import (
    RunnerStatus,
    SandboxOutput,
)
from services.sandbox import Sandbox

router = APIRouter()


def _get_sandbox(request: Request) -> Sandbox:
    """Return the service's sandbox.

    Args:
        request: The current request.

    Returns:
        The sandbox on the app's state.
    """
    sandbox: Sandbox = request.app.state.sandbox
    return sandbox


SandboxDep = Annotated[Sandbox, Depends(_get_sandbox)]


@router.get(path="/status")
def runner_status(sandbox: SandboxDep) -> RunnerStatus:
    """Report whether the runner can run code.

    Args:
        sandbox: Where code runs.

    Returns:
        The runner's availability.
    """
    return sandbox.status()


@router.post(path="/run")
def run(
    body: RunRequest,
    sandbox: SandboxDep,
) -> SandboxOutput:
    """Run one payload in a fresh container.

    Args:
        body: The payload and its time limit.
        sandbox: Where code runs.

    Returns:
        The parsed results and how the container ended.

    Raises:
        RunnerBusyError: If no sandbox was free in time; answered with a 503.
        RunnerUnavailableError: If the runner fails; answered with a 503.
    """
    return sandbox.run(
        payload=body.payload,
        wall_clock=body.wall_clock,
    )
