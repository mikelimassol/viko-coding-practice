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


BOX = [
    "box = Box()",
    {"check": "box.get(1)"},
    {"raises": "box.get(2)"},
]


def _script_run(
    value: Any = 5,
    error: str | None = "full",
) -> SandboxOutput:
    raised = {"type": "KeyError", "message": error, "line": 3, "traceback": ""}
    steps = [
        {"status": "ok"},
        {"status": "ok", "value": value},
        {"status": "error", "error": raised} if error else {"status": "ok"},
    ]
    return _output(
        *(
            HarnessResult.model_validate(
                obj={"index": index, "status": "ok", "steps": steps, "durationMs": 1}
            )
            for index in range(9)
        )
    )


def _script_outputs(
    solution: SandboxOutput,
    brute: SandboxOutput,
) -> list[SandboxOutput]:
    script = {"script": BOX}
    generated = {"samples": [script] * 2, "small": [script] * 7, "large": [script]}
    large = _script_run()
    large.results = large.results[:1]
    return _outputs(
        generated=_values(generated),
        generated_again=_values(generated),
        solution=solution,
        brute=brute,
        solution_large=large,
    )


def _class_exercise(root: Path) -> Path:
    folder = _exercise(root=root)
    meta = json.loads((folder / "exercise.json").read_text())
    meta |= {"entrypoint": "Box", "exports": ["Box"]}
    (folder / "exercise.json").write_text(data=json.dumps(meta))
    return folder


def test_scripts_get_their_values_and_errors_from_the_solution(tmp_path: Path) -> None:
    folder = _class_exercise(root=tmp_path)
    build_cases(
        folder=folder,
        sandbox=FakeSandbox(
            outputs=_script_outputs(
                solution=_script_run(),
                brute=_script_run(),
            )
        ),
    )
    assert json.loads((folder / "samples.json").read_text())[0] == {
        "script": [
            {"run": "box = Box()"},
            {"run": "box.get(1)", "expected": 5},
            {
                "run": "box.get(2)",
                "error": {"type": "KeyError", "message": "full"},
            },
        ]
    }


@pytest.mark.parametrize(
    ("solution", "brute", "message"),
    [
        (_script_run(), _script_run(value=6), "disagree on 'box.get(1)'"),
        (_script_run(), _script_run(error="no"), "disagree on 'box.get(2)'"),
        (
            _script_run(error=None),
            _script_run(),
            "solution.py raised nothing at 'box.get(2)'",
        ),
        (
            _script_run(value={"__repr__": "x"}),
            _script_run(),
            "JSON can't hold for box.get(1)",
        ),
    ],
)
def test_a_script_that_fails_a_check_names_the_line(
    tmp_path: Path,
    solution: SandboxOutput,
    brute: SandboxOutput,
    message: str,
) -> None:
    folder = _class_exercise(root=tmp_path)
    with pytest.raises(AuthoringError) as caught:
        build_cases(
            folder=folder,
            sandbox=FakeSandbox(
                outputs=_script_outputs(
                    solution=solution,
                    brute=brute,
                )
            ),
        )
    assert message in str(caught.value)


@pytest.mark.parametrize(
    ("case", "message"),
    [
        ({"value": {"$list": [1]}}, "$list needs 'linked_list' in support"),
        ({"script": ["x = Nope()"]}, "unknown names ['Nope']"),
        ({"script": [{"check": "x = 1"}]}, "not an expression"),
        ({"script": [{"chek": "1"}]}, "samples.0"),
    ],
)
def test_a_bad_input_is_reported_before_the_solutions_run(
    tmp_path: Path,
    case: dict[str, Any],
    message: str,
) -> None:
    generated = {**GENERATED, "samples": [case, case]}
    sandbox = FakeSandbox(outputs=[_values(generated), _values(generated)])
    with pytest.raises(AuthoringError) as caught:
        build_cases(
            folder=_exercise(root=tmp_path),
            sandbox=sandbox,
        )
    assert message in str(caught.value)
    assert sandbox.runs <= 2
