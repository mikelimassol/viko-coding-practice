"""The runner harness: script cases, whose steps are lines of Python."""

from pathlib import Path
from typing import Any

from tests.unit.test_harness import run

STACK = """
class Stack:
    def __init__(self):
        self.items = []

    def push(self, item):
        self.items.append(item)

    def pop(self):
        if not self.items:
            raise IndexError("empty")
        return self.items.pop()
"""


def script(index: int, *lines: str) -> dict[str, Any]:
    """Build one script case as the app sends it; ``=`` marks a checked line."""
    return {
        "index": index,
        "script": [
            {"run": line.removeprefix("="), "value": line.startswith("=")}
            for line in lines
        ],
    }


def ok(value: object) -> dict[str, Any]:
    """Build the result of a step that did not raise."""
    return {"status": "ok", "value": value, "error": None}


def test_steps_share_state_and_report_their_values(tmp_path: Path) -> None:
    results = run(
        code=STACK,
        cases=[script(0, "s = Stack()", "s.push((1, 2))", "=s.pop()", "=len(s.items)")],
        tmp_path=tmp_path,
    )
    assert results == [
        {
            "index": 0,
            "status": "ok",
            "steps": [ok(None), ok(None), ok([1, 2]), ok(0)],
            "stdout": "",
            "error": None,
        }
    ]


def test_a_script_carries_on_after_a_step_that_raises(tmp_path: Path) -> None:
    results = run(
        code=STACK,
        cases=[script(0, "s = Stack()", "s.pop()", "s.push(1)", "=s.pop()")],
        tmp_path=tmp_path,
    )
    raised = results[0]["steps"][1]
    assert results[0]["status"] == "ok"
    assert raised["status"] == "error"
    assert raised["error"]["type"] == "IndexError"
    assert raised["error"]["message"] == "empty"
    assert raised["error"]["line"] == 11
    assert results[0]["steps"][3] == ok(1)


def test_names_set_by_one_case_are_gone_in_the_next(tmp_path: Path) -> None:
    results = run(
        code=STACK,
        cases=[script(0, "s = Stack()"), script(1, "s")],
        tmp_path=tmp_path,
    )
    assert results[1]["steps"][0]["error"]["type"] == "NameError"


def test_a_timeout_keeps_the_steps_before_it_and_ends_the_run(tmp_path: Path) -> None:
    results = run(
        code="def loop():\n    while True: pass",
        cases=[script(0, "=1 + 1", "loop()", "2"), script(1, "1")],
        tmp_path=tmp_path,
        time_limit_ms=100,
    )
    assert len(results) == 1
    assert results[0]["status"] == "timeout"
    assert results[0]["steps"] == [ok(2)]


def test_output_of_every_step_is_captured(tmp_path: Path) -> None:
    results = run(
        code="print('load')",
        cases=[script(0, "print('one')", "print('two')")],
        tmp_path=tmp_path,
    )
    assert results[0]["stdout"] == "load\none\ntwo\n"


def test_a_step_that_exits_is_an_error(tmp_path: Path) -> None:
    results = run(
        code="import sys\ndef leave(): sys.exit(3)",
        cases=[script(0, "leave()", "=1")],
        tmp_path=tmp_path,
    )
    steps = results[0]["steps"]
    assert steps[0]["error"]["type"] == "SystemExit"
    assert steps[1] == ok(1)


def test_a_value_nothing_checks_is_not_serialised(tmp_path: Path) -> None:
    code = (
        "class Node:\n"
        "    def link(self, nodes):\n"
        "        self.nodes = nodes\n"
        "        return self\n"
        "nodes = [Node() for _ in range(14)]\n"
    )
    results = run(
        code=code,
        cases=[
            script(0, "for node in nodes: node.link(nodes)", "nodes[0].link(nodes)")
        ],
        tmp_path=tmp_path,
        time_limit_ms=300,
    )
    assert results[0]["status"] == "ok"
    assert results[0]["steps"][1] == ok(None)


def test_the_tracebacks_of_a_script_share_one_limit(tmp_path: Path) -> None:
    code = "def deep(n):\n    return deep(n + 1) if n % 2 else shallow(n)\n"
    code += "def shallow(n):\n    return deep(n + 1)\n"
    results = run(
        code=code,
        cases=[script(0, *["deep(0)"] * 4)],
        tmp_path=tmp_path,
    )
    tracebacks = [step["error"]["traceback"] for step in results[0]["steps"]]
    assert tracebacks[0]
    assert sum(len(text) for text in tracebacks) <= 4096
