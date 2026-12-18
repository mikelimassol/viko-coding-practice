"""Check an exercise's two solutions against each other and against the clock."""

from authoring.exceptions import AuthoringError
from authoring.models import (
    Args,
    Draft,
)
from authoring.runs import (
    returned_values,
    run_cases,
)
from services.judge import values_match
from services.sandbox import Sandbox

SPEED_MARGIN = 5


def agreed_values(
    draft: Draft,
    sandbox: Sandbox,
    cases: list[Args],
) -> list[object]:
    """Run both solutions on small cases and require the same answers.

    Args:
        draft: The author's files.
        sandbox: Where the code runs.
        cases: The arguments of each call.

    Returns:
        The solution's value for each case.

    Raises:
        AuthoringError: If either fails, or they disagree.
    """
    values = []
    for name, code in (("solution.py", draft.solution), ("brute.py", draft.brute)):
        results = run_cases(
            sandbox=sandbox,
            name=name,
            code=code,
            function=draft.meta.entrypoint,
            cases=cases,
            time_limit_ms=draft.meta.time_limit_ms,
        )
        values.append(
            returned_values(
                name=name,
                cases=cases,
                results=results,
            )
        )
    solved, brute = values
    for args, fast, slow in zip(cases, solved, brute, strict=True):
        if not values_match(
            actual=fast,
            expected=slow,
            mode=draft.meta.compare,
        ):
            raise AuthoringError(
                f"the solutions disagree on {args}: "
                f"solution.py gives {fast}, brute.py gives {slow}"
            )
    return solved


def timed_value(
    draft: Draft,
    sandbox: Sandbox,
    number: int,
    args: Args,
) -> tuple[object, int]:
    """Require a large case to be too slow for brute.py and easy for solution.py.

    Args:
        draft: The author's files.
        sandbox: Where the code runs.
        number: The case's 1-based number, for error messages.
        args: The case's arguments.

    Returns:
        The solution's value, and how long it took in milliseconds.

    Raises:
        AuthoringError: If brute.py finishes, or solution.py fails or is too slow.
    """
    limit = draft.meta.time_limit_ms
    slow = run_cases(
        sandbox=sandbox,
        name="brute.py",
        code=draft.brute,
        function=draft.meta.entrypoint,
        cases=[args],
        time_limit_ms=limit,
    )
    if not slow or slow[0].status != "timeout":
        # A crash is not the same as being too fast, so report it first.
        returned_values(
            name="brute.py",
            cases=[args],
            results=slow,
        )
        raise AuthoringError(
            f"brute.py finished large case {number} in {slow[0].duration_ms} ms; "
            "make the case larger"
        )
    results = run_cases(
        sandbox=sandbox,
        name="solution.py",
        code=draft.solution,
        function=draft.meta.entrypoint,
        cases=[args],
        time_limit_ms=limit,
    )
    (value,) = returned_values(
        name="solution.py",
        cases=[args],
        results=results,
    )
    duration = results[0].duration_ms
    if duration * SPEED_MARGIN > limit:
        raise AuthoringError(
            f"solution.py took {duration} ms on large case {number}; "
            f"it needs {limit // SPEED_MARGIN} ms or less"
        )
    return value, duration
