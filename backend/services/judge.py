"""Judging: syntax pre-check and comparing sandbox results with expectations."""

import ast
import json
from typing import Any

from services.models import (
    Case,
    CaseStatus,
    CompareMode,
    ExceptionCase,
    Exercise,
    HarnessResult,
    HiddenSummary,
    JudgeOutcome,
    Kind,
    RunError,
    SampleResult,
    SandboxOutput,
    SyntaxErrorInfo,
    ValueCase,
    Verdict,
)

MAX_CODE_BYTES = 20 * 1024

_EXITED_ERROR = RunError(
    type="SystemExit",
    message="The process exited before this case finished",
    line=None,
    traceback="",
)


def check_syntax(code: str) -> SyntaxErrorInfo | None:
    """Parse the code without running it.

    Args:
        code: The user's code.

    Returns:
        The error's details, or None when the code parses.
    """
    try:
        ast.parse(source=code)
    except SyntaxError as error:
        return SyntaxErrorInfo(
            message=error.msg,
            line=error.lineno,
            column=error.offset,
        )
    except (ValueError, MemoryError, RecursionError) as error:
        return SyntaxErrorInfo(
            message=str(error) or "Source too complex to parse",
            line=None,
            column=None,
        )
    return None


def _exact(actual: Any, expected: Any) -> bool:
    """Compare two JSON values strictly.

    Args:
        actual: The returned value.
        expected: The expected value.

    Returns:
        True when equal, where a bool never equals a number.
    """
    if isinstance(actual, bool) or isinstance(expected, bool):
        return (
            isinstance(actual, bool)
            and isinstance(expected, bool)
            and actual == expected
        )
    if isinstance(actual, dict) and isinstance(expected, dict):
        return actual.keys() == expected.keys() and all(
            _exact(actual=actual[key], expected=expected[key]) for key in actual
        )
    if isinstance(actual, list) and isinstance(expected, list):
        return len(actual) == len(expected) and all(
            _exact(actual=a, expected=e) for a, e in zip(actual, expected, strict=True)
        )
    if isinstance(actual, (dict, list)) or isinstance(expected, (dict, list)):
        return False
    return bool(actual == expected)


def values_match(
    actual: Any,
    expected: Any,
    mode: CompareMode,
) -> bool:
    """Compare a returned value with the expected one.

    Args:
        actual: The returned value.
        expected: The expected value.
        mode: ``exact`` or ``unordered`` (top-level lists as multisets).

    Returns:
        True when they match.
    """
    if mode == "unordered" and isinstance(actual, list) and isinstance(expected, list):
        return sorted(json.dumps(x, sort_keys=True) for x in actual) == sorted(
            json.dumps(x, sort_keys=True) for x in expected
        )
    return _exact(actual=actual, expected=expected)


def _status_of(
    exercise: Exercise,
    case: Case,
    result: HarnessResult,
) -> CaseStatus:
    """Judge one case that has a result.

    Args:
        exercise: The exercise.
        case: The case.
        result: The harness result for it.

    Returns:
        The case's status.
    """
    if result.status == "timeout":
        return "timeout"
    if isinstance(case, ExceptionCase):
        if result.status != "error" or result.error is None:
            return "wrong_answer"
        expected = case.error
        if result.error.type == expected.type and (
            expected.message is None or result.error.message == expected.message
        ):
            return "passed"
        return "wrong_answer"
    if result.status == "error":
        return "runtime_error"
    mode = case.compare or exercise.meta.compare
    if values_match(actual=result.value, expected=case.expected, mode=mode):
        return "passed"
    return "wrong_answer"


def _sample_result(
    exercise: Exercise,
    index: int,
    case: ValueCase,
    status: CaseStatus,
    result: HarnessResult | None,
    error: RunError | None,
) -> SampleResult:
    """Build the user-facing details of a sample.

    Args:
        exercise: The exercise.
        index: The case's position.
        case: The sample case.
        status: Its status.
        result: The harness result, if there was one.
        error: The error to show when there is no result.

    Returns:
        The sample's result.
    """
    return SampleResult(
        index=index,
        status=status,
        function=exercise.function_for(case=case),
        args=case.args,
        expected=case.expected,
        actual=result.value if result is not None and result.status == "ok" else None,
        error=result.error if result is not None else error,
        stdout=result.stdout if result is not None else "",
        duration_ms=result.duration_ms if result is not None else None,
    )


def _verdict(statuses: list[CaseStatus]) -> Verdict:
    """Pick the verdict from the case statuses.

    Args:
        statuses: Every case's status, in order.

    Returns:
        The first failing status as a verdict, or ``accepted``.
    """
    for status in statuses:
        if status not in ("passed", "not_run"):
            verdict: Verdict = status
            return verdict
    return "accepted"


def _hidden_summary(statuses: list[CaseStatus]) -> HiddenSummary:
    """Count the hidden cases' statuses.

    Args:
        statuses: The hidden cases' statuses, in order.

    Returns:
        The counts and the first failure's ordinal.
    """
    first_failure = next(
        (n for n, s in enumerate(statuses, start=1) if s not in ("passed", "not_run")),
        None,
    )
    return HiddenSummary(
        total=len(statuses),
        passed=statuses.count("passed"),
        failed=statuses.count("wrong_answer"),
        errors=statuses.count("runtime_error") + statuses.count("memory_exceeded"),
        timeouts=statuses.count("timeout"),
        not_run=statuses.count("not_run"),
        first_failure=first_failure,
    )


def judge(
    exercise: Exercise,
    kind: Kind,
    output: SandboxOutput,
) -> JudgeOutcome:
    """Judge the sandbox's results against the exercise's expectations.

    Args:
        exercise: The exercise that was run.
        kind: ``run`` or ``submit``.
        output: What the sandbox returned.

    Returns:
        The verdict, counts, sample details and hidden summary.
    """
    cases = exercise.cases(kind=kind)
    sample_count = len(exercise.samples)
    by_index = {result.index: result for result in output.results}
    malformed = output.ended == "malformed"
    statuses: list[CaseStatus] = []
    results: list[HarnessResult | None] = []
    errors: list[RunError | None] = []
    stopped = False
    for index, case in enumerate(cases):
        result = None if malformed else by_index.get(index)
        error: RunError | None = None
        if malformed:
            status: CaseStatus = "not_run"
        elif result is not None:
            status = _status_of(exercise=exercise, case=case, result=result)
            stopped = result.status == "timeout" or stopped
        elif stopped:
            status = "not_run"
        else:
            stopped = True
            if output.ended == "wall_clock":
                status = "timeout"
            elif output.ended == "oom":
                status = "memory_exceeded"
            else:
                status = "runtime_error"
                error = _EXITED_ERROR
        statuses.append(status)
        results.append(result)
        errors.append(error)
    samples = [
        _sample_result(
            exercise=exercise,
            index=index,
            case=exercise.samples[index],
            status=statuses[index],
            result=results[index],
            error=errors[index],
        )
        for index in range(sample_count)
    ]
    return JudgeOutcome(
        verdict="runner_error" if malformed else _verdict(statuses=statuses),
        passed_count=statuses.count("passed"),
        total_count=len(cases),
        duration_ms=sum(r.duration_ms for r in results if r is not None),
        sample_results=samples,
        hidden_summary=(
            _hidden_summary(statuses=statuses[sample_count:])
            if kind == "submit"
            else None
        ),
        syntax_error=None,
    )


def syntax_error_outcome(
    exercise: Exercise,
    kind: Kind,
    error: SyntaxErrorInfo,
) -> JudgeOutcome:
    """Build the outcome for code that does not parse; nothing ran.

    Args:
        exercise: The exercise.
        kind: ``run`` or ``submit``.
        error: Where the code failed to parse.

    Returns:
        A ``syntax_error`` outcome with every case not run.
    """
    cases = exercise.cases(kind=kind)
    return JudgeOutcome(
        verdict="syntax_error",
        passed_count=0,
        total_count=len(cases),
        duration_ms=0,
        sample_results=[
            _sample_result(
                exercise=exercise,
                index=index,
                case=case,
                status="not_run",
                result=None,
                error=None,
            )
            for index, case in enumerate(exercise.samples)
        ],
        hidden_summary=(
            _hidden_summary(statuses=["not_run"] * len(exercise.hidden))
            if kind == "submit"
            else None
        ),
        syntax_error=error,
    )
