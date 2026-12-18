"""Run an exercise's ``generate.py``."""

from typing import Any

from pydantic import ValidationError

from authoring.exceptions import AuthoringError
from authoring.models import (
    Draft,
    GeneratedCases,
)
from authoring.runs import (
    returned_values,
    run_cases,
)
from services.catalog import MIN_ORIGINAL_HIDDEN
from services.sandbox import Sandbox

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
    cases = [{"seed": draft.meta.slug}]
    results = run_cases(
        sandbox=sandbox,
        name="generate.py",
        code=draft.generate,
        function="generate",
        cases=cases,
        time_limit_ms=GENERATE_LIMIT_MS,
    )
    return returned_values(
        name="generate.py",
        cases=cases,
        results=results,
    )[0]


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
        first = error.errors()[0]
        field = ".".join(str(part) for part in first["loc"])
        raise AuthoringError(f"generate.py: {field}: {first['msg']}") from error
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
