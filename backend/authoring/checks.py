"""Check an exercise's two solutions against each other and against the clock."""

from typing import Any

from authoring.answers import answers
from authoring.exceptions import AuthoringError
from authoring.models import (
    CaseInput,
    Draft,
    ScriptInput,
)
from authoring.runs import run_cases
from services.judge import values_match
from services.sandbox import Sandbox

SPEED_MARGIN = 5


def _require_same(
    draft: Draft,
    case: CaseInput,
    fast: Any,
    slow: Any,
) -> None:
    """Require the same answer from both solutions.

    Args:
        draft: The author's files.
        case: The input.
        fast: The answer of solution.py.
        slow: The answer of brute.py.

    Raises:
        AuthoringError: If they differ.
    """
    if isinstance(case, ScriptInput):
        pairs = [
            (repr(line.run), *answer)
            for line, *answer in zip(case.script, fast, slow, strict=True)
        ]
    else:
        pairs = [(str(case), fast, slow)]
    for source, one, other in pairs:
        if not values_match(
            actual=one,
            expected=other,
            mode="exact" if isinstance(case, ScriptInput) else draft.meta.compare,
        ):
            raise AuthoringError(
                f"the solutions disagree on {source}: "
                f"solution.py gives {one}, brute.py gives {other}"
            )


def agreed_values(
    draft: Draft,
    sandbox: Sandbox,
    cases: list[CaseInput],
) -> list[Any]:
    """Run both solutions on small cases and require the same answers.

    Args:
        draft: The author's files.
        sandbox: Where the code runs.
        cases: The inputs.

    Returns:
        The solution's answer for each case.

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
            support=draft.support,
        )
        values.append(
            answers(
                name=name,
                cases=cases,
                results=results,
            )
        )
    solved, brute = values
    for case, fast, slow in zip(cases, solved, brute, strict=True):
        _require_same(
            draft=draft,
            case=case,
            fast=fast,
            slow=slow,
        )
    return solved


def timed_value(
    draft: Draft,
    sandbox: Sandbox,
    number: int,
    case: CaseInput,
) -> tuple[Any, int]:
    """Require a large case to be too slow for brute.py and easy for solution.py.

    Args:
        draft: The author's files.
        sandbox: Where the code runs.
        number: The case's 1-based number, for error messages.
        case: The case's input.

    Returns:
        The solution's answer, and how long it took in milliseconds.

    Raises:
        AuthoringError: If brute.py finishes, or solution.py fails or is too slow.
    """
    limit = draft.meta.time_limit_ms
    slow = run_cases(
        sandbox=sandbox,
        name="brute.py",
        code=draft.brute,
        function=draft.meta.entrypoint,
        cases=[case],
        time_limit_ms=limit,
        support=draft.support,
    )
    if not slow or slow[0].status != "timeout":
        # A crash is not the same as being too fast, so report it first.
        answers(
            name="brute.py",
            cases=[case],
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
        cases=[case],
        time_limit_ms=limit,
        support=draft.support,
    )
    (value,) = answers(
        name="solution.py",
        cases=[case],
        results=results,
    )
    duration = results[0].duration_ms
    if duration * SPEED_MARGIN > limit:
        raise AuthoringError(
            f"solution.py took {duration} ms on large case {number}; "
            f"it needs {limit // SPEED_MARGIN} ms or less"
        )
    return value, duration
