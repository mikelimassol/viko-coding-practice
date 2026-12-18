"""Building an exercise's cases: every check, and what is written."""

import json
from pathlib import Path
from typing import Any

import pytest

from authoring.build import build_cases
from authoring.exceptions import AuthoringError
from services.models import (
    HarnessResult,
    RunError,
    SandboxOutput,
)
from tests.helpers import (
    FakeSandbox,
    ok_result,
    write_exercise,
)

SAMPLES: list[dict[str, Any]] = [{"value": 1}, {"value": "a"}]
SMALL: list[dict[str, Any]] = [{"value": number} for number in range(7)]
LARGE = [{"value": [0, 1]}]
GENERATED = {"samples": SAMPLES, "small": SMALL, "large": LARGE}


def _exercise(root: Path) -> Path:
    folder = write_exercise(root=root)
    (folder / "_authoring").mkdir()
    for name in ("brute.py", "generate.py"):
        (folder / "_authoring" / name).write_text(data="# unused by the fake\n")
    return folder


def _output(*results: HarnessResult) -> SandboxOutput:
    return SandboxOutput(
        results=list(results),
        ended="exited",
    )


def _values(*values: Any) -> SandboxOutput:
    return _output(
        *(
            ok_result(
                index=index,
                value=value,
            )
            for index, value in enumerate(values)
        )
    )


def _timed(
    status: str,
    duration_ms: int,
    value: Any = None,
) -> SandboxOutput:
    return _output(
        HarnessResult.model_validate(
            obj={
                "index": 0,
                "status": status,
                "value": value,
                "duration_ms": duration_ms,
            }
        )
    )


def _failed(line: int | None) -> HarnessResult:
    return HarnessResult(
        index=0,
        status="error",
        error=RunError(
            type="KeyError",
            message="x",
            line=line,
            traceback="",
        ),
        duration_ms=1,
    )


def _outputs(**overrides: SandboxOutput) -> list[SandboxOutput]:
    answers = [case["value"] for case in SAMPLES + SMALL]
    outputs = {
        "generated": _values(GENERATED),
        "generated_again": _values(GENERATED),
        "solution": _values(*answers),
        "brute": _values(*answers),
        "brute_large": _timed(
            status="timeout",
            duration_ms=1000,
        ),
        "solution_large": _timed(
            status="ok",
            duration_ms=200,
            value=[0, 1],
        ),
    }
    return list((outputs | overrides).values())


def test_writes_samples_then_small_and_large_hidden_cases(tmp_path: Path) -> None:
    folder = _exercise(root=tmp_path)
    report = build_cases(
        folder=folder,
        sandbox=FakeSandbox(outputs=_outputs()),
    )
    assert json.loads((folder / "samples.json").read_text()) == [
        {"args": {"value": 1}, "expected": 1},
        {"args": {"value": "a"}, "expected": "a"},
    ]
    hidden = (folder / "hidden.json").read_text()
    assert [case["args"] for case in json.loads(hidden)] == SMALL + LARGE
    assert hidden.splitlines()[1] == '  {"args": {"value": 0}, "expected": 0},'
    assert (report.samples, report.hidden) == (2, 8)
    assert report.slowest_ms == 200


def test_dry_run_checks_everything_and_writes_nothing(tmp_path: Path) -> None:
    folder = _exercise(root=tmp_path)
    before = {path: path.read_text() for path in folder.glob("*.json")}
    sandbox = FakeSandbox(outputs=_outputs())
    build_cases(
        folder=folder,
        sandbox=sandbox,
        dry_run=True,
    )
    assert sandbox.runs == 6
    assert {path: path.read_text() for path in folder.glob("*.json")} == before


@pytest.mark.parametrize(
    ("overrides", "message"),
    [
        (
            {"generated_again": _values({**GENERATED, "small": SMALL[::-1]})},
            "different cases each time",
        ),
        ({"generated": _values({"samples": SAMPLES})}, "generate.py: small"),
        (
            {
                "generated": _values({**GENERATED, "small": SMALL[:6]}),
                "generated_again": _values({**GENERATED, "small": SMALL[:6]}),
            },
            "needs at least 8 hidden cases, got 7",
        ),
        (
            {"brute": _values(1, "a", 0, 1, 2, 99, 4, 5, 6)},
            "disagree on {'value': 3}: solution.py gives 3, brute.py gives 99",
        ),
        (
            {
                "brute_large": _timed(
                    status="ok",
                    duration_ms=400,
                )
            },
            "brute.py finished large case 1 in 400 ms",
        ),
        (
            {
                "solution_large": _timed(
                    status="ok",
                    duration_ms=201,
                )
            },
            "solution.py took 201 ms on large case 1; it needs 200 ms or less",
        ),
        (
            {
                "solution": _output(_failed(line=3)),
            },
            "solution.py raised KeyError: x on line 3",
        ),
        (
            {
                "solution": SandboxOutput(
                    results=[],
                    ended="malformed",
                )
            },
            "solution.py returned output that can't be read",
        ),
        (
            {"brute_large": _output(_failed(line=None))},
            "brute.py raised KeyError: x",
        ),
        ({"brute_large": _output()}, "brute.py exited before it finished"),
        (
            {"solution": _values(1, "a", 0, {"__repr__": "{1: 2}"}, 2, 3, 4, 5, 6)},
            "solution.py returned a value that JSON can't hold for {'value': 1}",
        ),
        ({"generated": _values([1])}, "generate.py: Input should be"),
        (
            {
                "solution": SandboxOutput(
                    results=[],
                    ended="oom",
                )
            },
            "ran out of memory",
        ),
    ],
)
def test_a_failed_check_names_the_problem_and_writes_nothing(
    tmp_path: Path,
    overrides: dict[str, SandboxOutput],
    message: str,
) -> None:
    folder = _exercise(root=tmp_path)
    before = (folder / "hidden.json").read_text()
    with pytest.raises(AuthoringError) as caught:
        build_cases(
            folder=folder,
            sandbox=FakeSandbox(outputs=_outputs(**overrides)),
        )
    assert message in str(caught.value)
    assert (folder / "hidden.json").read_text() == before


@pytest.mark.parametrize(
    ("name", "text", "message"),
    [
        ("_authoring/brute.py", None, "brute.py"),
        ("solution.py", "def echo(:", "solution.py: line 1"),
        ("exercise.json", "{}", "exercise.json: slug"),
        ("exercise.json", "{", "exercise.json: Invalid JSON"),
        ("solution.py", "\udcff", "cannot read"),
    ],
)
def test_a_bad_file_is_reported_before_anything_runs(
    tmp_path: Path,
    name: str,
    text: str | None,
    message: str,
) -> None:
    folder = _exercise(root=tmp_path)
    if text is None:
        (folder / name).unlink()
    else:
        (folder / name).write_bytes(
            data=text.encode(errors="surrogateescape"),
        )
    sandbox = FakeSandbox()
    with pytest.raises(AuthoringError) as caught:
        build_cases(
            folder=folder,
            sandbox=sandbox,
        )
    assert message in str(caught.value)
    assert sandbox.runs == 0
