"""Judging: comparing sandbox results with expectations."""

from collections import Counter
from collections.abc import Hashable
from typing import Any

from services.models import (
    Case,
    CaseStatus,
    CompareMode,
    ExceptionCase,
    Exercise,
    ExpectedError,
    HarnessResult,
    HarnessStep,
    HiddenSummary,
    JudgeOutcome,
    Kind,
    RunError,
    SampleCase,
    SampleResult,
    SandboxOutput,
    ScriptCase,
    ScriptStep,
    StepResult,
    SyntaxErrorInfo,
    Verdict,
)

MAX_CODE_BYTES = 20 * 1024
ANY_EXCEPTION = "Exception"

_EXITED_ERROR = RunError(
    type="SystemExit",
    message="The process exited before this case finished",
    line=None,
    traceback="",
)


def _comparison_key(value: Any) -> Hashable:
    """Turn a JSON value into a key that is equal for matching values only.

    Both comparison modes use it, so they agree on what matches: 2 equals 2.0, a
    bool never equals a number, and an object's key order does not matter.

    Args:
        value: The JSON value.

    Returns:
        The key.
    """
    if isinstance(value, bool):
        return ("bool", value)
    if isinstance(value, (int, float)):
        return ("number", value)
    if isinstance(value, list):
        return ("list", tuple(_comparison_key(value=item) for item in value))
    if isinstance(value, dict):
        return (
            "dict",
            frozenset(
                (key, _comparison_key(value=item)) for key, item in value.items()
            ),
        )
    return ("other", value)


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
        return Counter(_comparison_key(value=item) for item in actual) == Counter(
            _comparison_key(value=item) for item in expected
        )
    return _comparison_key(value=actual) == _comparison_key(value=expected)


def _error_matches(
    error: RunError | None,
    expected: ExpectedError,
) -> bool:
    """Compare a raised exception with the expected one.

    Args:
        error: What was raised, if anything.
        expected: The expected type, where ``Exception`` accepts any, and message
            unless it is None.

    Returns:
        True when they match.
    """
    return (
        error is not None
        and expected.type in (error.type, ANY_EXCEPTION)
        and (expected.message is None or error.message == expected.message)
    )


def _step_status(
    step: ScriptStep,
    result: HarnessStep,
) -> CaseStatus:
    """Judge one script step that ran.

    Args:
        step: The step.
        result: The harness's result for it.

    Returns:
        The step's status.
    """
    if step.error is not None:
        matches = _error_matches(
            error=result.error,
            expected=step.error,
        )
        return "passed" if matches else "wrong_answer"
    if result.status == "error":
        return "runtime_error"
    if step.checks_value and not values_match(
        actual=result.value,
        expected=step.expected,
        mode="exact",
    ):
        return "wrong_answer"
    return "passed"


def _step_results(
    case: ScriptCase,
    result: HarnessResult | None,
) -> list[StepResult]:
    """Judge a script's steps.

    Args:
        case: The script case.
        result: The harness result for it, if there was one.

    Returns:
        One result per step. The step a timeout interrupted is a ``timeout``, and
        the other steps without a result are ``not_run``.
    """
    ran = (result.steps or []) if result is not None else []
    timed_out = result is not None and result.status == "timeout"
    # The code can swallow the timer's exception, so a timeout may report every step.
    interrupted = min(len(ran), len(case.script) - 1) if timed_out else None
    steps: list[StepResult] = []
    for position, step in enumerate(case.script):
        fields = step.model_dump(by_alias=False)
        if position < len(ran):
            status = _step_status(
                step=step,
                result=ran[position],
            )
            if status == "passed" and position == interrupted:
                status = "timeout"
            steps.append(
                StepResult(
                    **fields,
                    status=status,
                    actual=ran[position].value,
                    raised=ran[position].error,
                )
            )
            continue
        steps.append(
            StepResult(
                **fields,
                status="timeout" if position == interrupted else "not_run",
            )
        )
    return steps


def _script_status(
    case: ScriptCase,
    result: HarnessResult,
) -> CaseStatus:
    """Judge a script by its first step that did not pass.

    Args:
        case: The script case.
        result: The harness result for it.

    Returns:
        The case's status.
    """
    if result.status == "error":
        return "runtime_error"
    for step in _step_results(
        case=case,
        result=result,
    ):
        if step.status == "not_run":
            return "wrong_answer"
        if step.status != "passed":
            return step.status
    return "passed"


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
    if isinstance(case, ScriptCase):
        return _script_status(
            case=case,
            result=result,
        )
    if result.status == "timeout":
        return "timeout"
    if isinstance(case, ExceptionCase):
        matches = result.status == "error" and _error_matches(
            error=result.error,
            expected=case.error,
        )
        return "passed" if matches else "wrong_answer"
    if result.status == "error":
        return "runtime_error"
    mode = case.compare or exercise.meta.compare
    if values_match(
        actual=result.value,
        expected=case.expected,
        mode=mode,
    ):
        return "passed"
    return "wrong_answer"


def _sample_result(
    exercise: Exercise,
    index: int,
    case: SampleCase,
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
    if isinstance(case, ScriptCase):
        return SampleResult(
            index=index,
            status=status,
            steps=_step_results(
                case=case,
                result=result,
            ),
            error=result.error if result is not None else error,
            stdout=result.stdout if result is not None else "",
            duration_ms=result.duration_ms if result is not None else None,
        )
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
        The first failing status as a verdict, or ``accepted`` if every case passed.
    """
    for status in statuses:
        if status not in ("passed", "not_run"):
            verdict: Verdict = status
            return verdict
    # A case can only be left out after one that failed, so this should not happen.
    return "runner_error" if "not_run" in statuses else "accepted"


def _hidden_summary(statuses: list[CaseStatus]) -> HiddenSummary:
    """Count the hidden cases' statuses.

    Args:
        statuses: The hidden cases' statuses, in order.

    Returns:
        The counts and the first failure's ordinal.
    """
    first_failure = next(
        (
            ordinal
            for ordinal, status in enumerate(
                statuses,
                start=1,
            )
            if status not in ("passed", "not_run")
        ),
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
        # Nothing after the case that ended the run counts, whatever was reported.
        result = None if malformed or stopped else by_index.get(index)
        error: RunError | None = None
        if malformed or stopped:
            status: CaseStatus = "not_run"
        elif result is not None:
            status = _status_of(
                exercise=exercise,
                case=case,
                result=result,
            )
            stopped = result.status == "timeout" or result.load_failed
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
        verdict=_verdict(statuses=statuses),
        passed_count=statuses.count("passed"),
        total_count=len(cases),
        duration_ms=sum(result.duration_ms for result in results if result is not None),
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
