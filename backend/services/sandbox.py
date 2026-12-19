"""What Run and Submit need from the code runner (PLAN.md §5)."""

from typing import (
    Any,
    Protocol,
)

from services.models import (
    WALL_CLOCK_CAP_SECONDS,
    Case,
    Exercise,
    Kind,
    RunnerStatus,
    SandboxOutput,
    ScriptCase,
)

WALL_CLOCK_SLACK_SECONDS = 3


def _case_payload(
    exercise: Exercise,
    case: Case,
) -> dict[str, Any]:
    """Build what the harness needs to run one case.

    Args:
        exercise: The exercise.
        case: The case.

    Returns:
        ``{script}`` with each line and whether its value is needed, or
        ``{function, args}``.
    """
    if isinstance(case, ScriptCase):
        return {
            "script": [
                {
                    "run": step.run,
                    "value": step.checks_value,
                }
                for step in case.script
            ]
        }
    return {
        "function": exercise.function_for(case=case),
        "args": case.args,
    }


def build_payload(
    exercise: Exercise,
    kind: Kind,
    code: str,
) -> dict[str, Any]:
    """Build what the harness reads on stdin. Expected outputs are left out.

    Args:
        exercise: The exercise to run.
        kind: ``run`` sends the samples; ``submit`` adds the hidden cases.
        code: The user's code.

    Returns:
        ``{code, timeLimitMs, support, cases}``, each case ``{index, function, args}``
        or ``{index, script}``.
    """
    return {
        "code": code,
        "timeLimitMs": exercise.meta.time_limit_ms,
        "support": exercise.meta.support,
        "cases": [
            {
                "index": index,
                **_case_payload(
                    exercise=exercise,
                    case=case,
                ),
            }
            for index, case in enumerate(exercise.cases(kind=kind))
        ],
    }


def wall_clock_seconds(
    exercise: Exercise,
    kind: Kind,
) -> float:
    """Work out how long the whole container may run.

    Args:
        exercise: The exercise to run.
        kind: ``run`` or ``submit``.

    Returns:
        The sum of the case limits plus the slack, capped.
    """
    cases = len(exercise.cases(kind=kind))
    return min(
        cases * exercise.meta.time_limit_ms / 1000 + WALL_CLOCK_SLACK_SECONDS,
        WALL_CLOCK_CAP_SECONDS,
    )


class Sandbox(Protocol):
    """Runs payloads in the code runner; the API depends on this, not on Docker."""

    def status(self) -> RunnerStatus:
        """Report whether the runner can run code.

        Returns:
            The runner's availability.
        """
        ...

    def run(
        self,
        payload: dict[str, Any],
        wall_clock: float,
    ) -> SandboxOutput:
        """Run one payload in a fresh container.

        Args:
            payload: What the harness reads on stdin.
            wall_clock: Seconds the container may run, from its start.

        Returns:
            The parsed results and how the container ended.

        Raises:
            RunnerBusyError: If no sandbox was free in time.
            RunnerUnavailableError: If the runner fails at any point in the run.
        """
        ...
