"""Run an author's code on a list of cases in the runner container."""

import json

from authoring.exceptions import AuthoringError
from authoring.models import Args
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


def _run_batch(
    sandbox: Sandbox,
    name: str,
    code: str,
    function: str,
    cases: list[Args],
    time_limit_ms: int,
) -> list[HarnessResult]:
    """Run one container.

    Args:
        sandbox: Where the code runs.
        name: The file the code comes from, for error messages.
        code: The code.
        function: The function to call.
        cases: The arguments of each call.
        time_limit_ms: Limit per case.

    Returns:
        One result per case, or fewer if a case timed out.

    Raises:
        AuthoringError: If the container did not end by itself.
    """
    output: SandboxOutput = sandbox.run(
        payload={
            "code": code,
            "timeLimitMs": time_limit_ms,
            "support": [],
            "cases": [
                {"index": index, "function": function, "args": args}
                for index, args in enumerate(cases)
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
    cases: list[Args],
    time_limit_ms: int,
) -> list[HarnessResult]:
    """Run code on every case, in as many containers as the time cap needs.

    Args:
        sandbox: Where the code runs.
        name: The file the code comes from, for error messages.
        code: The code.
        function: The function to call.
        cases: The arguments of each call.
        time_limit_ms: Limit per case.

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
        )
    ]


def returned_values(
    name: str,
    cases: list[Args],
    results: list[HarnessResult],
) -> list[object]:
    """Take the returned values out of the results.

    Args:
        name: The file the code comes from, for error messages.
        cases: The arguments of each call.
        results: Their results.

    Returns:
        One value per case.

    Raises:
        AuthoringError: If a case raised, timed out, never ran, or returned a value
            that JSON can't hold.
    """
    for result in results:
        if result.error is not None:
            error = result.error
            place = "" if error.line is None else f" on line {error.line}"
            raise AuthoringError(f"{name} raised {error.type}: {error.message}{place}")
        if result.status != "ok":
            raise AuthoringError(f"{name} timed out after {result.duration_ms} ms")
    if len(results) != len(cases):
        raise AuthoringError(f"{name} exited before it finished every case")
    for args, result in zip(cases, results, strict=True):
        # The harness marks what it can't turn into JSON, such as {1: 2}.
        if '"__repr__":' in json.dumps(obj=result.value):
            raise AuthoringError(
                f"{name} returned a value that JSON can't hold for {args}"
            )
    return [result.value for result in results]
