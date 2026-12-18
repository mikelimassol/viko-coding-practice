"""The judge: syntax pre-check, comparison, verdicts and the hidden summary."""

import warnings
from pathlib import Path
from typing import Any

import pytest

from services.catalog import load_catalog
from services.judge import (
    check_syntax,
    judge,
    syntax_error_outcome,
    values_match,
)
from services.models import (
    CompareMode,
    Exercise,
    HarnessResult,
    RunError,
    SandboxOutput,
)
from tests.helpers import (
    HIDDEN_SENTINEL,
    write_exercise,
)


def exercise_of(
    tmp_path: Path,
    **overrides: Any,
) -> Exercise:
    write_exercise(
        root=tmp_path,
        **overrides,
    )
    return load_catalog(root=tmp_path).get(slug="echo")


def ok(index: int, value: Any) -> HarnessResult:
    return HarnessResult(
        index=index,
        status="ok",
        value=value,
        duration_ms=1,
    )


def fail(index: int, kind: str = "ValueError", message: str = "bad") -> HarnessResult:
    return HarnessResult(
        index=index,
        status="error",
        error=RunError(
            type=kind,
            message=message,
            line=1,
            traceback="",
        ),
        duration_ms=1,
    )


def timed_out(index: int) -> HarnessResult:
    return HarnessResult(
        index=index,
        status="timeout",
        duration_ms=1000,
    )


def output(
    *results: HarnessResult,
    ended: Any = "exited",
) -> SandboxOutput:
    return SandboxOutput(
        results=list(results),
        ended=ended,
    )


ALL_OK = [ok(0, 1), ok(1, "a"), ok(2, 2), ok(3, HIDDEN_SENTINEL), ok(4, [3])]
RAISES = {"args": {"value": 1}, "error": {"type": "ValueError", "message": "bad"}}


def test_all_passing_submit_is_accepted(tmp_path: Path) -> None:
    outcome = judge(
        exercise=exercise_of(tmp_path=tmp_path),
        kind="submit",
        output=output(*ALL_OK),
    )
    assert outcome.verdict == "accepted"
    assert outcome.passed_count == outcome.total_count == 5
    assert outcome.duration_ms == 5
    assert outcome.hidden_summary is not None
    assert outcome.hidden_summary.passed == 3
    assert outcome.hidden_summary.first_failure is None


def test_first_failing_case_decides_the_verdict(tmp_path: Path) -> None:
    outcome = judge(
        exercise=exercise_of(tmp_path=tmp_path),
        kind="run",
        output=output(ok(0, 99), fail(1)),
    )
    assert outcome.verdict == "wrong_answer"
    assert [s.status for s in outcome.sample_results] == [
        "wrong_answer",
        "runtime_error",
    ]
    assert outcome.sample_results[0].actual == 99
    assert outcome.sample_results[0].expected == 1


def test_exception_case_passes_on_matching_type_and_message(tmp_path: Path) -> None:
    exercise = exercise_of(
        tmp_path=tmp_path,
        hidden=[RAISES] * 3,
    )
    outcome = judge(
        exercise=exercise,
        kind="submit",
        output=output(ok(0, 1), ok(1, "a"), fail(2), fail(3), fail(4)),
    )
    assert outcome.verdict == "accepted"


def test_exception_case_with_wrong_message_fails(tmp_path: Path) -> None:
    exercise = exercise_of(
        tmp_path=tmp_path,
        hidden=[RAISES] * 3,
    )
    outcome = judge(
        exercise=exercise,
        kind="submit",
        output=output(ok(0, 1), ok(1, "a"), fail(2, message="other"), fail(3), fail(4)),
    )
    assert outcome.verdict == "wrong_answer"
    assert outcome.hidden_summary is not None
    assert outcome.hidden_summary.first_failure == 1


def test_exception_case_with_null_message_ignores_the_message(tmp_path: Path) -> None:
    any_message = {
        "args": {"value": 1},
        "error": {"type": "ValueError", "message": None},
    }
    exercise = exercise_of(
        tmp_path=tmp_path,
        hidden=[any_message] * 3,
    )
    outcome = judge(
        exercise=exercise,
        kind="submit",
        output=output(ok(0, 1), ok(1, "a"), fail(2, message="x"), fail(3), fail(4)),
    )
    assert outcome.verdict == "accepted"


def test_exception_case_that_returns_is_a_wrong_answer(tmp_path: Path) -> None:
    exercise = exercise_of(
        tmp_path=tmp_path,
        hidden=[RAISES] * 3,
    )
    outcome = judge(
        exercise=exercise,
        kind="submit",
        output=output(ok(0, 1), ok(1, "a"), ok(2, 5), fail(3), fail(4)),
    )
    assert outcome.verdict == "wrong_answer"


def test_value_case_that_raises_is_a_runtime_error(tmp_path: Path) -> None:
    outcome = judge(
        exercise=exercise_of(tmp_path=tmp_path),
        kind="run",
        output=output(fail(0), ok(1, "a")),
    )
    assert outcome.verdict == "runtime_error"
    assert outcome.sample_results[0].error is not None


def test_cases_after_a_timeout_are_not_run(tmp_path: Path) -> None:
    outcome = judge(
        exercise=exercise_of(tmp_path=tmp_path),
        kind="submit",
        output=output(ok(0, 1), ok(1, "a"), ok(2, 2), timed_out(3)),
    )
    assert outcome.verdict == "timeout"
    assert outcome.hidden_summary is not None
    assert outcome.hidden_summary.timeouts == 1
    assert outcome.hidden_summary.not_run == 1
    outcome = judge(
        exercise=exercise_of(tmp_path=tmp_path / "b"),
        kind="submit",
        output=output(ok(0, 1), ok(1, "a"), timed_out(2)),
    )
    assert outcome.hidden_summary is not None
    assert outcome.hidden_summary.timeouts == 1
    assert outcome.hidden_summary.not_run == 2


def test_wall_clock_kill_makes_first_missing_case_a_timeout(tmp_path: Path) -> None:
    outcome = judge(
        exercise=exercise_of(tmp_path=tmp_path),
        kind="submit",
        output=output(ok(0, 1), ended="wall_clock"),
    )
    assert outcome.verdict == "timeout"
    assert [s.status for s in outcome.sample_results] == ["passed", "timeout"]
    assert outcome.hidden_summary is not None
    assert outcome.hidden_summary.not_run == 3


def test_oom_makes_first_missing_case_memory_exceeded(tmp_path: Path) -> None:
    outcome = judge(
        exercise=exercise_of(tmp_path=tmp_path),
        kind="run",
        output=output(ended="oom"),
    )
    assert outcome.verdict == "memory_exceeded"
    assert [s.status for s in outcome.sample_results] == [
        "memory_exceeded",
        "not_run",
    ]


def test_process_exit_with_missing_results_is_a_runtime_error(tmp_path: Path) -> None:
    outcome = judge(
        exercise=exercise_of(tmp_path=tmp_path),
        kind="run",
        output=output(ok(0, 1)),
    )
    assert outcome.verdict == "runtime_error"
    error = outcome.sample_results[1].error
    assert error is not None
    assert error.type == "SystemExit"


def test_load_failure_leaves_every_later_case_not_run(tmp_path: Path) -> None:
    failed = fail(0, kind="NameError").model_copy(update={"load_failed": True})
    outcome = judge(
        exercise=exercise_of(tmp_path=tmp_path),
        kind="submit",
        output=output(failed, *ALL_OK[1:]),
    )
    assert outcome.verdict == "runtime_error"
    assert [s.status for s in outcome.sample_results] == ["runtime_error", "not_run"]
    assert outcome.sample_results[1].error is None
    assert outcome.hidden_summary is not None
    assert outcome.hidden_summary.not_run == 3
    assert outcome.hidden_summary.errors == 0


def test_malformed_output_is_a_runner_error(tmp_path: Path) -> None:
    outcome = judge(
        exercise=exercise_of(tmp_path=tmp_path),
        kind="submit",
        output=output(ended="malformed"),
    )
    assert outcome.verdict == "runner_error"
    assert all(s.status == "not_run" for s in outcome.sample_results)
    assert outcome.hidden_summary is not None
    assert outcome.hidden_summary.not_run == 3


def test_run_has_no_hidden_summary_and_counts_samples_only(tmp_path: Path) -> None:
    outcome = judge(
        exercise=exercise_of(tmp_path=tmp_path),
        kind="run",
        output=output(ok(0, 1), ok(1, "a")),
    )
    assert outcome.hidden_summary is None
    assert outcome.total_count == 2
    assert outcome.verdict == "accepted"


def test_hidden_summary_reports_first_failure_ordinal(tmp_path: Path) -> None:
    outcome = judge(
        exercise=exercise_of(tmp_path=tmp_path),
        kind="submit",
        output=output(ok(0, 1), ok(1, "a"), ok(2, 2), ok(3, HIDDEN_SENTINEL), ok(4, 0)),
    )
    assert outcome.hidden_summary is not None
    assert outcome.hidden_summary.first_failure == 3
    assert outcome.hidden_summary.failed == 1


def test_hidden_data_never_in_outcome(tmp_path: Path) -> None:
    outcome = judge(
        exercise=exercise_of(tmp_path=tmp_path),
        kind="submit",
        output=output(ok(0, 1), ok(1, "a"), ok(2, 0), ok(3, 0), ok(4, 0)),
    )
    assert HIDDEN_SENTINEL not in outcome.model_dump_json()


def test_unknown_result_index_is_ignored(tmp_path: Path) -> None:
    outcome = judge(
        exercise=exercise_of(tmp_path=tmp_path),
        kind="run",
        output=output(ok(0, 1), ok(1, "a"), ok(9, 0)),
    )
    assert outcome.verdict == "accepted"


def test_check_syntax_reports_line_and_column() -> None:
    error = check_syntax(code="def f(:\n")
    assert error is not None
    assert error.line == 1
    assert error.column is not None


def test_check_syntax_rejects_null_bytes() -> None:
    assert check_syntax(code="x = 1\0") is not None


def test_check_syntax_reports_source_too_complex_to_parse() -> None:
    assert check_syntax(code="-" * 20000 + "1") is not None


def test_check_syntax_accepts_valid_code() -> None:
    assert check_syntax(code="x = 1\n") is None


def test_syntax_error_outcome_runs_nothing(tmp_path: Path) -> None:
    error = check_syntax(code="def f(:\n")
    assert error is not None
    outcome = syntax_error_outcome(
        exercise=exercise_of(tmp_path=tmp_path),
        kind="submit",
        error=error,
    )
    assert outcome.verdict == "syntax_error"
    assert outcome.passed_count == 0
    assert outcome.total_count == 5
    assert outcome.duration_ms == 0
    assert all(s.status == "not_run" for s in outcome.sample_results)
    assert outcome.hidden_summary is not None
    assert outcome.hidden_summary.not_run == 3
    assert outcome.syntax_error == error


@pytest.mark.parametrize(
    ("actual", "expected", "mode", "matches"),
    [
        (1, 1, "exact", True),
        (True, 1, "exact", False),
        (2, 2.0, "exact", True),
        ([1, 2], [2, 1], "exact", False),
        ([1, 2], [2, 1], "unordered", True),
        ([[1], [2]], [[2], [1]], "unordered", True),
        ([1, 1, 2], [1, 2, 2], "unordered", False),
        ({"__repr__": "<generator>"}, [1], "exact", False),
        ([2, 1], [1, 2.0], "unordered", True),
        ([[2, {"a": 1}]], [[2.0, {"a": 1.0}]], "unordered", True),
        ([True], [1], "unordered", False),
        ([[True]], [[1]], "unordered", False),
        ([{"a": False}], [{"a": 0}], "unordered", False),
        ([[1, 2]], [[2, 1]], "unordered", False),
        ([None, "a"], ["a", None], "unordered", True),
        ({"a": 1, "b": [2]}, {"b": [2.0], "a": 1}, "exact", True),
        ({"a": 1}, {"a": True}, "exact", False),
        ("1", 1, "exact", False),
    ],
)
def test_values_match(
    actual: Any,
    expected: Any,
    mode: CompareMode,
    matches: bool,
) -> None:
    assert (
        values_match(
            actual=actual,
            expected=expected,
            mode=mode,
        )
        is matches
    )


@pytest.mark.parametrize(
    ("code", "line"),
    [
        ("x = 1\nreturn x\n", 2),
        ("x = 1\n\nbreak\n", 3),
        ("def f(a, a):\n    pass\n", 1),
    ],
    ids=["return-outside-function", "break-outside-loop", "duplicate-parameter"],
)
def test_check_syntax_reports_compile_time_errors(
    code: str,
    line: int,
) -> None:
    error = check_syntax(code=code)
    assert error is not None
    assert error.line == line


def test_check_syntax_does_not_warn() -> None:
    with warnings.catch_warnings():
        warnings.simplefilter(action="error")
        assert check_syntax(code="x = 1 is 1\ny = '\\d'\n") is None


@pytest.mark.parametrize(
    ("stop", "ended", "stopped_status"),
    [
        ([timed_out(0)], "exited", "timeout"),
        ([], "exited", "runtime_error"),
        ([], "wall_clock", "timeout"),
        ([], "oom", "memory_exceeded"),
    ],
    ids=["timed-out", "missing", "wall-clock", "oom"],
)
def test_results_after_the_first_stop_do_not_count(
    tmp_path: Path,
    stop: list[HarnessResult],
    ended: str,
    stopped_status: str,
) -> None:
    outcome = judge(
        exercise=exercise_of(tmp_path=tmp_path),
        kind="submit",
        output=output(*stop, *ALL_OK[1:], ended=ended),
    )
    assert [s.status for s in outcome.sample_results] == [stopped_status, "not_run"]
    assert outcome.sample_results[1].actual is None
    assert outcome.passed_count == 0
    assert outcome.hidden_summary is not None
    assert outcome.hidden_summary.not_run == 3
    assert outcome.duration_ms == sum(result.duration_ms for result in stop)
