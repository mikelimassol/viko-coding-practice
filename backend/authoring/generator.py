"""Run an exercise's ``generate.py``."""

from typing import Any

from pydantic import ValidationError

from authoring.answers import answers
from authoring.exceptions import AuthoringError
from authoring.models import (
    CaseInput,
    Draft,
    GeneratedCases,
    ScriptInput,
)
from authoring.problems import first_problem
from authoring.runs import run_cases
from services.catalog import MIN_ORIGINAL_HIDDEN
from services.models import (
    ScriptCase,
    ScriptStep,
)
from services.sandbox import Sandbox
from services.script import check_script
from services.support import (
    NODE_NAMES,
    check_value,
)

GENERATE_LIMIT_MS = 10_000


def _generate_once(
    draft: Draft,
    sandbox: Sandbox,
) -> Any:
    """Call ``generate(seed)`` in a container, with the slug as the seed.

    Args:
        draft: The author's files.
        sandbox: Where the code runs.

    Returns:
        What it returned.

    Raises:
        AuthoringError: If it failed.
    """
    cases: list[CaseInput] = [{"seed": draft.meta.slug}]
    results = run_cases(
        sandbox=sandbox,
        name="generate.py",
        code=draft.generate,
        function="generate",
        cases=cases,
        time_limit_ms=GENERATE_LIMIT_MS,
        support={},
    )
    return answers(
        name="generate.py",
        cases=cases,
        results=results,
    )[0]


def _check_input(
    draft: Draft,
    case: CaseInput,
) -> None:
    """Check an input as the catalog will, before anything runs it.

    Args:
        draft: The author's files.
        case: The input.

    Raises:
        ValueError: If a script line is not valid, or a list or tree is malformed.
    """
    if isinstance(case, ScriptInput):
        steps = [
            ScriptStep(
                run=line.run,
                expected=None,
            )
            if line.gives == "value"
            else ScriptStep(run=line.run)
            for line in case.script
        ]
        check_script(
            case=ScriptCase(script=steps),
            names=draft.meta.exports
            + [NODE_NAMES[name] for name in draft.meta.support],
        )
        return
    check_value(
        value=list(case.values()),
        support=draft.meta.support,
    )


def generate_cases(
    draft: Draft,
    sandbox: Sandbox,
) -> GeneratedCases:
    """Generate the cases, and check that they are valid and repeatable.

    Args:
        draft: The author's files.
        sandbox: Where the code runs.

    Returns:
        The cases.

    Raises:
        AuthoringError: If a check fails.
    """
    generated = _generate_once(
        draft=draft,
        sandbox=sandbox,
    )
    try:
        cases = GeneratedCases.model_validate(obj=generated)
    except ValidationError as error:
        raise AuthoringError(f"generate.py: {first_problem(error=error)}") from error
    for case in cases.samples + cases.small + cases.large:
        try:
            _check_input(
                draft=draft,
                case=case,
            )
        except ValueError as error:
            raise AuthoringError(f"generate.py: {error}") from error
    hidden = len(cases.small) + len(cases.large)
    if hidden < MIN_ORIGINAL_HIDDEN:
        raise AuthoringError(
            f"generate.py needs at least {MIN_ORIGINAL_HIDDEN} hidden cases, "
            f"got {hidden}"
        )
    # A second container has a different hash seed, so this also catches sets.
    again = _generate_once(
        draft=draft,
        sandbox=sandbox,
    )
    if again != generated:
        raise AuthoringError(
            "generate.py returns different cases each time; "
            "use random.Random(seed) and sort any set"
        )
    return cases
