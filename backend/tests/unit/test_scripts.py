"""Script cases in the app: startup checks, the payload and the judge."""

import json
from pathlib import Path
from typing import Any

import pytest

from exceptions import CatalogError
from services.catalog import load_catalog
from services.judge import judge
from services.models import (
    Exercise,
    HarnessResult,
    HarnessStep,
    JudgeOutcome,
    RunError,
    SampleResult,
    SandboxOutput,
)
from services.sandbox import build_payload
from tests.helpers import (
    HIDDEN_SENTINEL,
    write_exercise,
)

VALUE = {"args": {"value": 1}, "expected": 1}
SCRIPT = {
    "script": [
        {"run": "x = echo(1)"},
        {"run": "x", "expected": 1},
        {"run": "echo(None)", "expected": None},
        {"run": "echo()", "error": {"type": "TypeError", "message": None}},
    ]
}
ERROR = RunError(
    type="TypeError",
    message="m",
    line=1,
    traceback="",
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


def ok(value: Any = None) -> HarnessStep:
    return HarnessStep(
        status="ok",
        value=value,
    )


def raised(error: RunError = ERROR) -> HarnessStep:
    return HarnessStep(
        status="error",
        error=error,
    )


PASSING = [ok(), ok(1), ok(None), raised()]


def judged(
    tmp_path: Path,
    steps: list[HarnessStep] | None,
    **result: Any,
) -> JudgeOutcome:
    """Judge a Run whose first sample is SCRIPT and whose second one passes."""
    exercise = exercise_of(
        tmp_path=tmp_path,
        samples=[SCRIPT, VALUE],
    )
    first = HarnessResult.model_validate(
        {"index": 0, "status": "ok", "steps": steps, "duration_ms": 1, **result}
    )
    second = HarnessResult(
        index=1,
        status="ok",
        value=1,
        duration_ms=1,
    )
    return judge(
        exercise=exercise,
        kind="run",
        output=SandboxOutput(
            results=[first, second],
            ended="exited",
        ),
    )


def statuses(outcome: JudgeOutcome) -> list[str]:
    steps = outcome.sample_results[0].steps
    assert steps is not None
    return [step.status for step in steps]


@pytest.mark.parametrize(
    "line",
    [
        "x = echo(1)",
        "[y for y in echo([1])]",
        "import json",
        "for item in [1, 2]: echo(item)",
        "def twice(x): return echo(x) * 2",
        "try: echo()\nexcept TypeError as error: print(error)",
        "sorted(echo([2, 1]), key=lambda n: -n)",
    ],
)
def test_valid_lines_load(tmp_path: Path, line: str) -> None:
    exercise = exercise_of(
        tmp_path=tmp_path,
        samples=[{"script": [{"run": line}]}, VALUE],
    )
    assert exercise.samples[0].model_dump() == {"script": [{"run": line}]}


@pytest.mark.parametrize(
    ("steps", "message"),
    [
        ([], "script"),
        ([{"run": "echo("}], "not valid Python"),
        ([{"run": "ehco(1)"}], "'ehco'"),
        ([{"run": "x"}, {"run": "x = 1"}], "'x'"),
        ([{"run": "x = 1", "expected": 1}], "not an expression"),
        ([{"run": "echo(1);", "expected": None}], "not an expression"),
        ([{"run": "return 1"}], "not valid Python"),
        ([{"run": "[y for y in echo([1])]"}, {"run": "y"}], "'y'"),
        ([{"run": "(lambda: ehco(1))()"}], "'ehco'"),
        ([{"run": "exit()"}], "'exit'"),
        (
            [
                {
                    "run": "echo(1)",
                    "expected": 1,
                    "error": {"type": "E", "message": None},
                }
            ],
            "both",
        ),
        ([{"run": "echo(1)", "let": "x"}], "let"),
    ],
)
def test_invalid_scripts_are_rejected(
    tmp_path: Path,
    steps: list[dict[str, Any]],
    message: str,
) -> None:
    write_exercise(
        root=tmp_path,
        hidden=[VALUE, VALUE, {"script": steps}],
    )
    with pytest.raises(CatalogError) as caught:
        load_catalog(root=tmp_path)
    assert "hidden.json" in str(caught.value)
    assert message in str(caught.value)


def test_payload_sends_only_the_lines(tmp_path: Path) -> None:
    exercise = exercise_of(
        tmp_path=tmp_path,
        hidden=[
            VALUE,
            VALUE,
            {
                "script": [
                    {"run": "echo(1)", "expected": HIDDEN_SENTINEL},
                    {
                        "run": "echo(2)",
                        "error": {"type": HIDDEN_SENTINEL, "message": None},
                    },
                ]
            },
        ],
    )
    payload = build_payload(
        exercise=exercise,
        kind="submit",
        code="",
    )
    assert payload["cases"][4] == {
        "index": 4,
        "script": [
            {"run": "echo(1)", "value": True},
            {"run": "echo(2)", "value": False},
        ],
    }
    assert HIDDEN_SENTINEL not in json.dumps(payload)


def test_a_script_passes_when_every_step_does(tmp_path: Path) -> None:
    outcome = judged(
        tmp_path=tmp_path,
        steps=PASSING,
    )
    assert outcome.verdict == "accepted"
    assert statuses(outcome=outcome) == ["passed"] * 4


@pytest.mark.parametrize(
    ("position", "step", "status"),
    [
        (0, raised(), "runtime_error"),
        (1, ok(2), "wrong_answer"),
        (1, raised(), "runtime_error"),
        (2, ok(0), "wrong_answer"),
        (3, ok(), "wrong_answer"),
        (
            3,
            raised(error=ERROR.model_copy(update={"type": "KeyError"})),
            "wrong_answer",
        ),
    ],
)
def test_the_first_failing_step_decides(
    tmp_path: Path,
    position: int,
    step: HarnessStep,
    status: str,
) -> None:
    steps = list(PASSING)
    steps[position] = step
    outcome = judged(
        tmp_path=tmp_path,
        steps=steps,
    )
    assert outcome.verdict == status
    assert outcome.sample_results[0].status == status
    assert statuses(outcome=outcome)[position] == status


def test_a_timeout_is_on_the_step_that_did_not_finish(tmp_path: Path) -> None:
    outcome = judged(
        tmp_path=tmp_path,
        steps=PASSING[:2],
        status="timeout",
    )
    assert outcome.verdict == "timeout"
    assert statuses(outcome=outcome) == ["passed", "passed", "timeout", "not_run"]


def test_a_timeout_the_code_swallowed_never_passes(tmp_path: Path) -> None:
    outcome = judged(
        tmp_path=tmp_path,
        steps=PASSING,
        status="timeout",
    )
    assert outcome.verdict == "timeout"
    assert outcome.sample_results[0].status == "timeout"
    assert statuses(outcome=outcome) == ["passed", "passed", "passed", "timeout"]


def test_a_failure_before_a_timeout_decides(tmp_path: Path) -> None:
    outcome = judged(
        tmp_path=tmp_path,
        steps=[ok(), ok(2)],
        status="timeout",
    )
    assert outcome.verdict == "wrong_answer"
    assert outcome.sample_results[1].status == "not_run"


def test_code_that_fails_to_load_runs_no_step(tmp_path: Path) -> None:
    outcome = judged(
        tmp_path=tmp_path,
        steps=None,
        status="error",
        error=ERROR,
        load_failed=True,
    )
    assert outcome.verdict == "runtime_error"
    assert statuses(outcome=outcome) == ["not_run"] * 4


@pytest.mark.parametrize("steps", [None, [], PASSING[:3]])
def test_missing_steps_never_pass(
    tmp_path: Path,
    steps: list[HarnessStep] | None,
) -> None:
    outcome = judged(
        tmp_path=tmp_path,
        steps=steps,
    )
    assert outcome.verdict == "wrong_answer"


def test_a_stored_result_keeps_the_difference_between_none_and_unchecked(
    tmp_path: Path,
) -> None:
    result = judged(
        tmp_path=tmp_path,
        steps=PASSING,
    ).sample_results[0]
    stored = result.model_dump(mode="json")
    assert "expected" not in stored["steps"][0]
    assert stored["steps"][2]["expected"] is None
    again = SampleResult.model_validate(stored)
    assert again.model_dump(mode="json") == stored


def test_expecting_exception_accepts_any_exception(tmp_path: Path) -> None:
    exercise = exercise_of(
        tmp_path=tmp_path,
        samples=[
            {
                "script": [
                    {"run": "echo()", "error": {"type": "Exception", "message": None}}
                ]
            },
            VALUE,
        ],
    )
    result = HarnessResult(
        index=0,
        status="ok",
        steps=[raised()],
        duration_ms=1,
    )
    outcome = judge(
        exercise=exercise,
        kind="run",
        output=SandboxOutput(
            results=[result],
            ended="exited",
        ),
    )
    assert outcome.sample_results[0].status == "passed"


def test_names_defined_by_a_step_are_known_later(tmp_path: Path) -> None:
    script = {
        "script": [
            {"run": "def twice(x): return echo(x) * 2"},
            {"run": "twice(2)", "expected": 4},
        ]
    }
    exercise = exercise_of(
        tmp_path=tmp_path,
        samples=[script, VALUE],
    )
    assert exercise.samples[0].model_dump() == script
