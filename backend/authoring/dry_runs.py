"""Build an exercise's ``dry_run.json`` from its ``_authoring/dry_run.py``.

``dry_run`` takes the arguments of a sample, or the lines of a script, and returns
``(answer, sections)``. The answer must be the one the sample expects. ``trace`` and
``play`` (``tracing.py``) run the real solution, so the drawings show its own
variables. The code above each group of pictures must be copied from ``solution.py``.
"""

import json
from itertools import groupby
from pathlib import Path
from textwrap import dedent
from typing import Any

from pydantic import ValidationError

from authoring.answers import answers
from authoring.exceptions import AuthoringError
from authoring.models import CaseInput
from authoring.problems import first_problem
from authoring.runs import run_cases
from services.dry_run import FILE_NAME
from services.judge import values_match
from services.models import (
    DryRun,
    DryRunGraph,
    DryRunGrid,
    DryRunRow,
    DryRunTree,
    Exercise,
    ScriptCase,
    ValueCase,
)
from services.sandbox import Sandbox

SCRIPT_NAME = "dry_run.py"
LIMIT_MS = 5_000
# The headings that draw.idea, draw.cost and draw.remember give.
_FRAME = ["The idea", "Time and space", "Remember this"]
_PICTURES = (DryRunRow, DryRunGrid, DryRunTree, DryRunGraph)
_TOOLS = [
    Path(__file__).with_name(name=name)
    for name in ("drawing.py", "diagrams.py", "tracing.py")
]


def build_dry_runs(
    folder: Path,
    exercise: Exercise,
    sandbox: Sandbox,
) -> list[DryRun]:
    """Draw a dry run of each sample, and check its answer.

    Args:
        folder: The exercise folder.
        exercise: The loaded exercise.
        sandbox: Where the author's code runs.

    Returns:
        One dry run per sample.

    Raises:
        AuthoringError: If the script is missing, fails, draws something malformed or
            gets a wrong answer.
        RunnerUnavailableError: If the runner can't run code.
    """
    path = folder / "_authoring" / SCRIPT_NAME
    try:
        script = path.read_text(encoding="utf-8")
    except OSError as error:
        raise AuthoringError(f"cannot read {path}: {error}") from error
    inputs = [
        _input(
            case=case,
            exercise=exercise,
        )
        for case in exercise.samples
    ]
    results = run_cases(
        sandbox=sandbox,
        name=SCRIPT_NAME,
        # The solution comes first, so that a class can be used and looked into.
        code="\n\n".join(
            [
                exercise.solution,
                *(path.read_text(encoding="utf-8") for path in _TOOLS),
                f"SOLUTION = {exercise.solution!r}",
                script,
            ]
        ),
        function="dry_run",
        cases=inputs,
        time_limit_ms=LIMIT_MS,
        support=exercise.support,
    )
    drawn = answers(
        name=SCRIPT_NAME,
        cases=inputs,
        results=results,
    )
    return [
        _checked(
            number=number,
            case=case,
            value=value,
            exercise=exercise,
        )
        for number, (case, value) in enumerate(
            zip(exercise.samples, drawn, strict=True),
            start=1,
        )
    ]


def write_dry_runs(
    folder: Path,
    dry_runs: list[DryRun],
) -> None:
    """Write ``dry_run.json``, with one section per line.

    Args:
        folder: The exercise folder.
        dry_runs: What to write.
    """
    cases = []
    for dry_run in dry_runs:
        sections = ",\n    ".join(
            json.dumps(
                obj=section.model_dump(exclude_defaults=True),
                ensure_ascii=False,
            )
            for section in dry_run.sections
        )
        cases.append('  {"sections": [\n    ' + sections + "\n  ]}")
    (folder / FILE_NAME).write_text(
        data="[\n" + ",\n".join(cases) + "\n]\n",
        encoding="utf-8",
    )


def _input(
    case: ValueCase | ScriptCase,
    exercise: Exercise,
) -> CaseInput:
    """Build what ``dry_run`` is called with.

    Args:
        case: The sample.
        exercise: The exercise.

    Returns:
        Its arguments, or the lines of its script. If the samples call more than one
        function, its name comes first, as ``function``.
    """
    if isinstance(case, ScriptCase):
        return {
            "script": [
                {
                    "run": step.run,
                    "check": "expected" in step.model_fields_set,
                    "raises": step.error is not None,
                }
                for step in case.script
            ]
        }
    if any(getattr(sample, "function", None) for sample in exercise.samples):
        return {"function": exercise.function_for(case=case), **case.args}
    return case.args


def _expected(case: ValueCase | ScriptCase) -> Any:
    """Find the answer that ``dry_run`` must reach.

    Args:
        case: The sample.

    Returns:
        The expected value, or a list of those that a script checks.
    """
    if isinstance(case, ScriptCase):
        return [
            step.expected for step in case.script if "expected" in step.model_fields_set
        ]
    return case.expected


def _checked(
    number: int,
    case: ValueCase | ScriptCase,
    value: Any,
    exercise: Exercise,
) -> DryRun:
    """Check what ``dry_run`` returned for one sample.

    Args:
        number: The sample's 1-based number, for error messages.
        case: The sample.
        value: What was returned.
        exercise: The exercise.

    Returns:
        The dry run.

    Raises:
        AuthoringError: If the answer is wrong, or the drawing malformed.
    """
    if not isinstance(value, list) or len(value) != 2:
        raise AuthoringError(f"sample {number}: return (answer, sections)")
    answer, sections = value
    expected = _expected(case=case)
    if not values_match(
        actual=answer,
        expected=expected,
        mode=case.compare or exercise.meta.compare
        if isinstance(case, ValueCase)
        else "exact",
    ):
        raise AuthoringError(
            f"sample {number}: the dry run ends with {answer}, not {expected}"
        )
    try:
        dry_run = DryRun.model_validate(obj={"sections": sections})
    except ValidationError as error:
        raise AuthoringError(
            f"sample {number}: {first_problem(error=error)}"
        ) from error
    _check_code(
        number=number,
        dry_run=dry_run,
        solution=exercise.solution,
    )
    titles = [section.title for section in dry_run.sections]
    if (titles[:1] + titles[-2:]) != _FRAME:
        raise AuthoringError(
            f"sample {number}: needs draw.idea first, draw.cost and draw.remember last"
        )
    return dry_run


def _check_code(
    number: int,
    dry_run: DryRun,
    solution: str,
) -> None:
    """Check the code above each group of pictures.

    Args:
        number: The sample's 1-based number, for error messages.
        dry_run: The dry run.
        solution: The source of solution.py.

    Raises:
        AuthoringError: If pictures have no code, or the code is not from the solution
            or was shown before.
    """
    shown: set[str] = set()
    for section in dry_run.sections:
        place = f"sample {number}: {section.title}"
        if section.code is None:
            if any(isinstance(figure, _PICTURES) for figure in section.figures):
                raise AuthoringError(f"{place}: pictures need the code behind them")
            continue
        if section.code in shown:
            raise AuthoringError(f"{place}: shows the same code again")
        if not _quotes(
            code=section.code,
            solution=solution,
        ):
            raise AuthoringError(f"{place}: solution.py has no {section.code!r}")
        shown.add(section.code)


def _quotes(
    code: str,
    solution: str,
) -> bool:
    """Tell whether code is copied from the solution.

    Args:
        code: Whole lines, where a line of ``...`` stands for lines left out.
        solution: The source of solution.py.

    Returns:
        True when every part is in the solution, whatever its indentation.
    """
    lines = solution.splitlines()
    parts = [
        list(part)
        for left_out, part in groupby(
            code.splitlines(),
            key=lambda line: line.strip() == "...",
        )
        if not left_out
    ]
    return bool(parts) and all(
        any(
            dedent("\n".join(lines[start : start + len(part)]))
            == dedent("\n".join(part))
            for start in range(len(lines))
        )
        for part in parts
    )
