"""Say whether the code runner is available."""

from fastapi import APIRouter

from api.dependencies import SandboxDep
from api.schemas import RunnerStatusResponse

router = APIRouter(prefix="/runner")


@router.get(path="/status")
def runner_status(sandbox: SandboxDep) -> RunnerStatusResponse:
    """Report whether Run and Submit can work.

    Args:
        sandbox: The code runner.

    Returns:
        Its availability and, if unavailable, the reason.
    """
    return RunnerStatusResponse.model_validate(
        obj=sandbox.status(),
        from_attributes=True,
    )
