"""Run the harness and the supervisor in-process, for the unit tests."""

from pathlib import Path
from typing import Any

from tests.helpers import load_runner_module

harness = load_runner_module(name="harness")
supervisor = load_runner_module(name="supervisor")


def case(index: int, function: str, args: dict[str, Any]) -> dict[str, Any]:
    """Build one payload case."""
    return {"index": index, "function": function, "args": args}


def payload_of(
    code: str,
    cases: list[dict[str, Any]],
    time_limit_ms: int = 1000,
    support: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Build what the app sends."""
    return {
        "code": code,
        "timeLimitMs": time_limit_ms,
        "support": support or {},
        "cases": cases,
    }


def run(
    code: str,
    cases: list[dict[str, Any]],
    tmp_path: Path,
    time_limit_ms: int = 1000,
    support: dict[str, str] | None = None,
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
                support=support,
            ),
            ask=session.handle,
            emit=results.append,
        )
    finally:
        session.close()
    return results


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
