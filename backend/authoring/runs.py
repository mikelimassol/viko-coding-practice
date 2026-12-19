"""Run an author's code on a list of cases in the runner container."""

from typing import Any

from authoring.exceptions import AuthoringError
from authoring.models import (
    CaseInput,
    ScriptInput,
)
from services.models import (
    WALL_CLOCK_CAP_SECONDS,
    HarnessResult,
    SandboxOutput,
)
from services.sandbox import (
    WALL_CLOCK_SLACK_SECONDS,
    Sandbox,
)

_ENDINGS = {
    "wall_clock": "could not be stopped at its time limit",
    "oom": "ran out of memory",
    "malformed": "returned output that can't be read, or more than 512 KB in one run",
}


def _case_payload(
    function: str,
    case: CaseInput,
) -> dict[str, Any]:
    """Build what the harness needs to run one case.

    Args:
        function: The function that calls use.
        case: The input.

    Returns:
        ``{script}`` or ``{function, args}``.
    """
    if isinstance(case, ScriptInput):
        return {
            "script": [
                {"run": line.run, "value": line.gives == "value"}
                for line in case.script
            ]
        }
    return {"function": function, "args": case}


def _run_batch(
    sandbox: Sandbox,
    name: str,
    code: str,
    function: str,
    cases: list[CaseInput],
    time_limit_ms: int,
    support: dict[str, str],
) -> list[HarnessResult]:
    """Run one container.

    Args:
        sandbox: Where the code runs.
        name: The file the code comes from, for error messages.
        code: The code.
        function: The function to call.
        cases: The inputs.
        time_limit_ms: Limit per case.
        support: The source of each support module, by name.

    Returns:
        One result per case, or fewer if a case timed out.

    Raises:
        AuthoringError: If the container did not end by itself.
    """
    output: SandboxOutput = sandbox.run(
        payload={
            "code": code,
            "timeLimitMs": time_limit_ms,
            "support": support,
            "cases": [
                {
                    "index": index,
                    **_case_payload(
                        function=function,
                        case=case,
                    ),
                }
                for index, case in enumerate(cases)
            ],
        },
        wall_clock=len(cases) * time_limit_ms / 1000 + WALL_CLOCK_SLACK_SECONDS,
    )
    if output.ended != "exited":
        raise AuthoringError(f"{name} {_ENDINGS[output.ended]}")
    return output.results


def run_cases(
    sandbox: Sandbox,
    name: str,
    code: str,
    function: str,
    cases: list[CaseInput],
    time_limit_ms: int,
    support: dict[str, str],
) -> list[HarnessResult]:
    """Run code on every case, in as many containers as the time cap needs.

    Args:
        sandbox: Where the code runs.
        name: The file the code comes from, for error messages.
        code: The code.
        function: The function to call.
        cases: The inputs.
        time_limit_ms: Limit per case.
        support: The source of each support module, by name.

    Returns:
        The results in case order.

    Raises:
        AuthoringError: If a container did not end by itself.
    """
    seconds = WALL_CLOCK_CAP_SECONDS - WALL_CLOCK_SLACK_SECONDS
    size = seconds * 1000 // time_limit_ms
    return [
        result
        for start in range(0, len(cases), size)
        for result in _run_batch(
            sandbox=sandbox,
            name=name,
            code=code,
            function=function,
            cases=cases[start : start + size],
            time_limit_ms=time_limit_ms,
            support=support,
        )
    ]
