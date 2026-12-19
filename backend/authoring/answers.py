"""Turn an author's results into the case data that is compared and written."""

import json
from typing import Any

from authoring.exceptions import AuthoringError
from authoring.models import (
    Args,
    CaseInput,
    ScriptInput,
    ScriptLine,
)
from services.models import (
    HarnessResult,
    HarnessStep,
    RunError,
)


def answers(
    name: str,
    cases: list[CaseInput],
    results: list[HarnessResult],
) -> list[Any]:
    """Take what each case gave out of the results.

    Args:
        name: The file the code comes from, for error messages.
        cases: The inputs.
        results: Their results.

    Returns:
        One answer per case: the returned value of a call, or the steps of a script
        as its case file holds them.

    Raises:
        AuthoringError: If a case timed out, never ran, raised where it should not,
            did not raise where it should, or gave a value that JSON can't hold.
    """
    for result in results:
        if result.error is not None:
            raise _raised(
                name=name,
                error=result.error,
            )
        if result.status != "ok":
            raise AuthoringError(f"{name} timed out after {result.duration_ms} ms")
    if len(results) != len(cases):
        raise AuthoringError(f"{name} exited before it finished every case")
    return [
        _script_answer(
            name=name,
            case=case,
            steps=result.steps or [],
        )
        if isinstance(case, ScriptInput)
        else _json_value(
            name=name,
            value=result.value,
            source=case,
        )
        for case, result in zip(cases, results, strict=True)
    ]


def case_data(
    case: CaseInput,
    answer: Any,
) -> dict[str, Any]:
    """Build a case as its file holds it.

    Args:
        case: The input.
        answer: Its answer, from ``answers``.

    Returns:
        ``{"script"}``, or ``{"args", "expected"}``.
    """
    if isinstance(case, ScriptInput):
        return {"script": answer}
    return {"args": case, "expected": answer}


def _raised(
    name: str,
    error: RunError,
    where: str = "",
) -> AuthoringError:
    """Describe an exception the author's code should not have raised.

    Args:
        name: The file the code comes from.
        error: The exception.
        where: The script line that raised it, if any.

    Returns:
        The error to raise.
    """
    place = "" if error.line is None else f" on line {error.line}"
    return AuthoringError(f"{name} raised {error.type}: {error.message}{place}{where}")


def _json_value(
    name: str,
    value: Any,
    source: Args | str,
) -> Any:
    """Check that a value has a JSON form.

    Args:
        name: The file the code comes from.
        value: The value as the harness reports it.
        source: What gave the value.

    Returns:
        The value, unchanged.

    Raises:
        AuthoringError: If the harness had to replace a part of it.
    """
    # The harness marks what it can't turn into JSON, such as {1: 2}.
    if '"__repr__":' in json.dumps(obj=value):
        raise AuthoringError(
            f"{name} returned a value that JSON can't hold for {source}"
        )
    return value


def _script_answer(
    name: str,
    case: ScriptInput,
    steps: list[HarnessStep],
) -> list[dict[str, Any]]:
    """Add what each line of a script gave.

    Args:
        name: The file the code comes from.
        case: The script.
        steps: The lines' results.

    Returns:
        The steps, as a case file holds them.

    Raises:
        AuthoringError: If a line did not do what the author marked.
    """
    return [
        _step_answer(
            name=name,
            line=line,
            step=step,
        )
        for line, step in zip(case.script, steps, strict=True)
    ]


def _step_answer(
    name: str,
    line: ScriptLine,
    step: HarnessStep,
) -> dict[str, Any]:
    """Add what one line gave.

    Args:
        name: The file the code comes from.
        line: The line.
        step: Its result.

    Returns:
        The step, as a case file holds it.

    Raises:
        AuthoringError: If the line did not do what the author marked.
    """
    if line.gives == "error":
        if step.error is None:
            raise AuthoringError(f"{name} raised nothing at {line.run!r}")
        error = {"type": step.error.type, "message": step.error.message}
        return {"run": line.run, "error": error}
    if step.error is not None:
        raise _raised(
            name=name,
            error=step.error,
            where=f" at {line.run!r}",
        )
    if line.gives == "nothing":
        return {"run": line.run}
    value = _json_value(
        name=name,
        value=step.value,
        source=line.run,
    )
    return {"run": line.run, "expected": value}
