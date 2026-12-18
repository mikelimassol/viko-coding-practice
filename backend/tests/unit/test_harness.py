"""The runner harness: case execution, capture and serialisation (in-process)."""

import json
import os
import resource
import subprocess
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

from tests.helpers import (
    REPO_ROOT,
    load_runner_module,
)

HARNESS_PATH = REPO_ROOT / "runner" / "harness.py"


harness = load_runner_module(name="harness")
supervisor = load_runner_module(name="supervisor")


def case(index: int, function: str, args: dict[str, Any]) -> dict[str, Any]:
    """Build one payload case."""
    return {"index": index, "function": function, "args": args}


def payload_of(
    code: str,
    cases: list[dict[str, Any]],
    time_limit_ms: int = 1000,
) -> dict[str, Any]:
    """Build what the app sends."""
    return {
        "code": code,
        "timeLimitMs": time_limit_ms,
        "support": [],
        "cases": cases,
    }


def run(
    code: str,
    cases: list[dict[str, Any]],
    tmp_path: Path,
    time_limit_ms: int = 1000,
) -> list[dict[str, Any]]:
    """Run cases in-process and return the emitted results."""
    results: list[dict[str, Any]] = []
    session = harness.Session(capture_dir=str(tmp_path))
    try:
        supervisor.supervise(
            payload=payload_of(
                code=code,
                cases=cases,
                time_limit_ms=time_limit_ms,
            ),
            ask=session.handle,
            emit=results.append,
        )
    finally:
        session.close()
    return results


def test_value_case_returns_serialised_value(tmp_path: Path) -> None:
    results = run(
        code="def f(a, b): return (a, b)",
        cases=[case(0, "f", {"x": 1, "y": [2]})],
        tmp_path=tmp_path,
    )
    result = results[0]
    assert result.pop("durationMs") >= 0
    assert result == {
        "index": 0,
        "status": "ok",
        "value": [1, [2]],
        "stdout": "",
        "error": None,
    }


def test_args_are_positional_in_listed_order(tmp_path: Path) -> None:
    code = "def f(b, a): return b - a"
    results = run(
        code=code,
        cases=[case(0, "f", {"first": 5, "second": 2})],
        tmp_path=tmp_path,
    )
    assert results[0]["value"] == 3


def test_ref_arg_resolves_exported_name(tmp_path: Path) -> None:
    code = "LIMIT = 3\ndef f(n): return n"
    results = run(
        code=code,
        cases=[case(0, "f", {"n": {"$ref": "LIMIT"}})],
        tmp_path=tmp_path,
    )
    assert results[0]["value"] == 3


def test_exception_reports_type_message_and_line(tmp_path: Path) -> None:
    code = 'def f():\n    raise ValueError("value not in array")'
    result = run(
        code=code,
        cases=[case(0, "f", {})],
        tmp_path=tmp_path,
    )[0]
    assert result["status"] == "error"
    assert result["error"]["type"] == "ValueError"
    assert result["error"]["message"] == "value not in array"
    assert result["error"]["line"] == 2
    assert "<solution>" in result["error"]["traceback"]


def test_exception_without_args_has_empty_message(tmp_path: Path) -> None:
    result = run(
        code="def f(): raise KeyError()",
        cases=[case(0, "f", {})],
        tmp_path=tmp_path,
    )[0]
    assert result["error"]["message"] == ""


def test_timeout_stops_after_first_timed_out_case(tmp_path: Path) -> None:
    code = "def f():\n    while True: pass"
    results = run(
        code=code,
        cases=[case(i, "f", {}) for i in range(3)],
        tmp_path=tmp_path,
        time_limit_ms=100,
    )
    assert [r["status"] for r in results] == ["timeout"]


def test_module_error_fails_first_case_only(tmp_path: Path) -> None:
    results = run(
        code="1/0",
        cases=[case(0, "f", {}), case(1, "f", {})],
        tmp_path=tmp_path,
    )
    assert len(results) == 1
    assert results[0]["index"] == 0
    assert results[0]["error"]["type"] == "ZeroDivisionError"
    assert results[0]["loadFailed"] is True


def test_case_error_is_not_a_load_failure(tmp_path: Path) -> None:
    results = run(
        code="def f(): return 1/0",
        cases=[case(0, "f", {}), case(1, "f", {})],
        tmp_path=tmp_path,
    )
    assert [r["status"] for r in results] == ["error", "error"]
    assert not any(r.get("loadFailed") for r in results)


def test_top_level_output_goes_to_the_first_case(tmp_path: Path) -> None:
    results = run(
        code='print("loading")\ndef f(): print("called")',
        cases=[case(0, "f", {}), case(1, "f", {})],
        tmp_path=tmp_path,
    )
    assert [r["stdout"] for r in results] == ["loading\ncalled\n", "called\n"]


def test_top_level_output_limit_counts_bytes(tmp_path: Path) -> None:
    results = run(
        code='print("é" * 1500)\ndef f(): print("é" * 1500)',
        cases=[case(0, "f", {})],
        tmp_path=tmp_path,
    )
    stdout = results[0]["stdout"]
    assert len(stdout.encode()) <= harness.OUTPUT_LIMIT
    assert stdout.startswith("é" * 1500 + "\né")
    assert "\ufffd" not in stdout


def test_top_level_timeout_is_a_load_failure(tmp_path: Path) -> None:
    results = run(
        code='print("loading")\nwhile True: pass',
        cases=[case(0, "f", {}), case(1, "f", {})],
        tmp_path=tmp_path,
        time_limit_ms=100,
    )
    assert [r["status"] for r in results] == ["timeout"]
    assert results[0]["loadFailed"] is True
    assert results[0]["stdout"] == "loading\n"


def test_top_level_output_shares_the_first_case_limit(tmp_path: Path) -> None:
    results = run(
        code='print("a" * 4000)\ndef f(): print("b" * 4000)',
        cases=[case(0, "f", {})],
        tmp_path=tmp_path,
    )
    assert len(results[0]["stdout"]) == harness.OUTPUT_LIMIT
    assert results[0]["stdout"].startswith("a" * 4000 + "\nb")


def test_system_exit_is_an_error(tmp_path: Path) -> None:
    result = run(
        code="def f(): raise SystemExit(3)",
        cases=[case(0, "f", {})],
        tmp_path=tmp_path,
    )[0]
    assert result["status"] == "error"
    assert result["error"]["type"] == "SystemExit"


def test_missing_function_is_name_error(tmp_path: Path) -> None:
    result = run(
        code="x = 1",
        cases=[case(0, "f", {})],
        tmp_path=tmp_path,
    )[0]
    assert result["status"] == "error"
    assert result["error"]["type"] == "NameError"


def test_stdout_is_captured_per_case_and_cut_at_4kb(tmp_path: Path) -> None:
    code = "def f(n):\n    if n: print('x' * 10_000)\n    return n"
    results = run(
        code=code,
        cases=[case(0, "f", {"n": 1}), case(1, "f", {"n": 0})],
        tmp_path=tmp_path,
    )
    assert len(results[0]["stdout"]) == 4096
    assert results[1]["stdout"] == ""


def test_printed_result_line_is_only_stdout(tmp_path: Path) -> None:
    fake = '{"index": 0, "status": "ok", "value": 3}'
    code = f"def f():\n    print({fake!r})\n    return 1"
    result = run(
        code=code,
        cases=[case(0, "f", {})],
        tmp_path=tmp_path,
    )[0]
    assert result["value"] == 1
    assert "status" in result["stdout"]


def test_write_past_file_size_limit_is_an_ordinary_error_and_later_cases_run(
    tmp_path: Path,
) -> None:
    soft, hard = resource.getrlimit(resource.RLIMIT_FSIZE)
    resource.setrlimit(resource.RLIMIT_FSIZE, (65536, hard))
    try:
        code = "def f(n):\n    print('x' * n)\n    return n"
        results = run(
            code=code,
            cases=[case(0, "f", {"n": 500_000}), case(1, "f", {"n": 3})],
            tmp_path=tmp_path,
        )
    finally:
        resource.setrlimit(resource.RLIMIT_FSIZE, (soft, hard))
    assert results[0]["status"] == "error"
    assert results[0]["error"]["type"] == "OSError"
    assert results[1]["status"] == "ok"
    assert results[1]["stdout"] == "xxx\n"


def test_fds_are_restored_after_run(tmp_path: Path) -> None:
    before = os.fstat(1)
    run(
        code="def f(): print('hi')",
        cases=[case(0, "f", {})],
        tmp_path=tmp_path,
    )
    after = os.fstat(1)
    assert (before.st_ino, before.st_dev) == (after.st_ino, after.st_dev)


def _generator() -> object:
    return (i for i in range(3))


def _self_containing() -> list[object]:
    items: list[object] = [1]
    items.append(items)
    return items


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ((1, 2), [1, 2]),
        ({3, 1}, [1, 3]),
        (True, True),
        (float("nan"), {"__repr__": "nan"}),
        ({1: "a"}, {"__repr__": "{1: 'a'}"}),
        ({"a": (1, {2})}, {"a": [1, [2]]}),
    ],
)
def test_serialise(
    value: object,
    expected: object,
) -> None:
    assert harness.serialise(value=value) == expected


def test_serialise_generator_is_repr_only() -> None:
    out = harness.serialise(value=_generator())
    assert list(out) == ["__repr__"]


def test_serialise_self_containing_list_terminates() -> None:
    out = harness.serialise(value=_self_containing())
    assert out[0] == 1
    assert list(out[1]) == ["__repr__"]


def test_serialise_user_class_instance(tmp_path: Path) -> None:
    code = (
        "class P:\n    def __init__(self):\n        self.x = 1\n        self._h = 2\n"
        "def f(): return P()"
    )
    result = run(
        code=code,
        cases=[case(0, "f", {})],
        tmp_path=tmp_path,
    )[0]
    assert result["value"] == {"__class__": "P", "x": 1}


def test_huge_int_return_falls_back_to_repr(tmp_path: Path) -> None:
    result = run(
        code="def f(): return 10**5000",
        cases=[case(0, "f", {})],
        tmp_path=tmp_path,
    )[0]
    assert result["status"] == "ok"
    assert list(result["value"]) == ["__repr__"]
    json.dumps(result)


def test_swallowed_timeout_is_still_a_timeout(tmp_path: Path) -> None:
    code = "def f():\n    try:\n        while True: pass\n    except:\n        return 7"
    results = run(
        code=code,
        cases=[case(0, "f", {}), case(1, "f", {})],
        tmp_path=tmp_path,
        time_limit_ms=200,
    )
    assert [r["status"] for r in results] == ["timeout"]
    assert "value" not in results[0]


def test_main_sends_stray_output_to_devnull(tmp_path: Path) -> None:
    forged = '{"index": 0, "status": "ok", "value": 99, "stdout": "", "error": null}'
    code = (
        "import os, sys, threading, time\n"
        "def late():\n    time.sleep(0.3)\n"
        f"    os.write(1, ({forged!r} + '\\n').encode())\n"
        "def f():\n"
        f"    sys.__stdout__.write({forged!r} + '\\n')\n"
        "    threading.Thread(target=late).start()\n"
        "    return 1\n"
    )
    requests = [
        {"code": code, "timeLimitMs": 1000, "id": "a"},
        {"function": "f", "args": {}, "id": "b"},
    ]
    done = subprocess.run(
        [sys.executable, "-I", "-S", str(HARNESS_PATH)],
        input="".join(json.dumps(request) + "\n" for request in requests),
        capture_output=True,
        text=True,
        check=True,
    )
    answers = [json.loads(line) for line in done.stdout.splitlines()]
    assert [answer["id"] for answer in answers] == ["a", "b"]
    assert answers[1]["value"] == 1


def test_lone_surrogates_are_escaped_everywhere(tmp_path: Path) -> None:
    code = (
        "class Box:\n"
        "    def __init__(self): self.text = '\\ud800'\n"
        "def value(): return ['\\ud800', {'\\ud800': 1}, {'\\ud800'}, Box()]\n"
        "def fail():\n"
        "    print('\\ud800')\n"
        "    raise ValueError('bad \\ud800')\n"
    )
    results = run(
        code=code,
        cases=[case(0, "value", {}), case(1, "fail", {})],
        tmp_path=tmp_path,
    )
    escaped = "\\ud800"
    assert results[0]["value"] == [
        escaped,
        {escaped: 1},
        [escaped],
        {"__class__": "Box", "text": escaped},
    ]
    assert results[1]["error"]["message"] == f"bad {escaped}"
    json.dumps(
        results,
        ensure_ascii=False,
    ).encode("utf-8")  # no surrogate is left


def test_ordinary_unicode_is_unchanged() -> None:
    text = "caf\u00e9 \U0001f600 \\ud800 \n\0"
    assert harness.serialise(value={text: text}) == {text: text}


@pytest.mark.parametrize(
    "code",
    [
        (
            "from __future__ import annotations\n"
            "from dataclasses import dataclass\n"
            "@dataclass\n"
            "class P:\n"
            "    x: int\n"
            "def f(): return P(1)\n"
        ),
        (
            "from dataclasses import dataclass\n"
            "@dataclass\n"
            "class P:\n"
            "    x: int\n"
            "    n: 'P | None' = None\n"
            "def f(): return P(1).x\n"
        ),
    ],
    ids=["future-annotations", "self-reference"],
)
def test_dataclasses_work_and_the_module_is_unregistered(
    code: str,
    tmp_path: Path,
) -> None:
    before = sys.modules.get("solution")
    result = run(
        code=code,
        cases=[case(0, "f", {})],
        tmp_path=tmp_path,
    )[0]
    assert result["status"] == "ok", result["error"]
    assert result["value"] in (1, {"__class__": "P", "x": 1})
    assert sys.modules.get("solution") is before


def test_previous_solution_module_is_restored(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    mine = ModuleType("solution")
    monkeypatch.setitem(sys.modules, "solution", mine)
    code = "import sys\ndef f(): return sys.modules['solution'].f is f"
    assert (
        run(
            code=code,
            cases=[case(0, "f", {})],
            tmp_path=tmp_path,
        )[0]["value"]
        is True
    )
    assert sys.modules["solution"] is mine
