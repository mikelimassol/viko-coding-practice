"""Build an exercise's samples.json and hidden.json."""

from pathlib import Path

from authoring.checks import (
    agreed_values,
    timed_value,
)
from authoring.draft import read_draft
from authoring.generator import generate_cases
from authoring.models import BuildReport
from authoring.writer import write_cases
from services.sandbox import Sandbox


def build_cases(
    folder: Path,
    sandbox: Sandbox,
    dry_run: bool = False,
) -> BuildReport:
    """Generate an exercise's cases, check them, and write the case files.

    Nothing is written unless every check passes.

    Args:
        folder: The exercise folder.
        sandbox: Where the author's code runs.
        dry_run: Whether to check everything but write nothing.

    Returns:
        What was built.

    Raises:
        AuthoringError: If a check fails.
        RunnerUnavailableError: If the runner can't run code.
    """
    draft = read_draft(folder=folder)
    cases = generate_cases(
        draft=draft,
        sandbox=sandbox,
    )
    values = agreed_values(
        draft=draft,
        sandbox=sandbox,
        cases=cases.samples + cases.small,
    )
    slowest = 0
    for number, case in enumerate(cases.large, start=1):
        value, duration = timed_value(
            draft=draft,
            sandbox=sandbox,
            number=number,
            case=case,
        )
        values.append(value)
        slowest = max(slowest, duration)
    samples = len(cases.samples)
    hidden = cases.small + cases.large
    if not dry_run:
        write_cases(
            path=folder / "samples.json",
            cases=cases.samples,
            values=values[:samples],
        )
        write_cases(
            path=folder / "hidden.json",
            cases=hidden,
            values=values[samples:],
        )
    return BuildReport(
        samples=samples,
        hidden=len(hidden),
        slowest_ms=slowest,
        limit_ms=draft.meta.time_limit_ms,
    )
