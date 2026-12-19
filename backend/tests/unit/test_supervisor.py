"""The supervisor with a real harness process, outside the container."""

import sys
import time
from collections.abc import Iterator
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

from tests.helpers import load_runner_module

supervisor: ModuleType = load_runner_module(name="supervisor")

LOAD = {"code": "def f(n): return n", "support": {}, "timeLimitMs": 200}


@pytest.fixture
def worker() -> Iterator[Any]:
    """A harness process with a 200 ms limit."""
    process = supervisor.Worker(time_limit_s=0.2)
    yield process
    process.stop()


def scripted(
    source: str,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> Any:
    """Start a worker that runs ``source`` in place of the harness."""
    path = tmp_path / "fake.py"
    path.write_text(data="import json, os, sys, time\n" + source)
    monkeypatch.setattr(
        target=supervisor,
        name="HARNESS",
        value=path,
    )
    return supervisor.Worker(time_limit_s=0.2)


def test_answers_come_back_in_order(worker: Any) -> None:
    assert worker.ask(request=LOAD)["status"] == "ok"
    for n in (1, 2):
        assert worker.ask(request={"function": "f", "args": {"n": n}})["value"] == n


def test_a_process_that_ends_has_no_answer(worker: Any) -> None:
    code = "import os\ndef f(): os._exit(0)"
    worker.ask(request={**LOAD, "code": code})
    assert worker.ask(request={"function": "f", "args": {}}) is None
    assert worker.ask(request={"function": "f", "args": {}}) is None


@pytest.mark.parametrize(
    "source",
    [
        "print('rubbish', flush=True)\ntime.sleep(9)",
        "print('[]', flush=True)\ntime.sleep(9)",
        "print('{}', flush=True)\ntime.sleep(9)",
        'print(\'{"id": "guess"}\', flush=True)\ntime.sleep(9)',
        "os.write(1, b'{}\\n{}\\n')\ntime.sleep(9)",
        "sys.stdout.write('x' * 600_000)\ntime.sleep(9)",
    ],
    ids=["text", "list", "no-id", "wrong-id", "two-lines", "oversized"],
)
def test_anything_but_the_answer_is_refused(
    source: str,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    worker = scripted(
        source=source,
        monkeypatch=monkeypatch,
        tmp_path=tmp_path,
    )
    try:
        with pytest.raises(supervisor.BadReplyError):
            worker.ask(request=LOAD)
    finally:
        worker.stop()


def test_silence_is_a_timeout(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    worker = scripted(
        source="time.sleep(9)",
        monkeypatch=monkeypatch,
        tmp_path=tmp_path,
    )
    try:
        reply = worker.ask(request=LOAD)
    finally:
        worker.stop()
    assert reply["status"] == "timeout"
    assert 600 <= reply["durationMs"] < 2000


def test_a_request_that_is_never_read_is_a_timeout(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    worker = scripted(
        source="time.sleep(9)",
        monkeypatch=monkeypatch,
        tmp_path=tmp_path,
    )
    started = time.monotonic()
    try:
        reply = worker.ask(request={"args": "x" * 1_000_000})
    finally:
        worker.stop()
    assert reply["status"] == "timeout"
    assert time.monotonic() - started < 2


def test_accented_output_is_not_inflated(capsys: pytest.CaptureFixture[str]) -> None:
    supervisor.Output().emit(result={"stdout": "\u00e9" * 1000})
    assert len(capsys.readouterr().out.encode()) < 2100


@pytest.mark.parametrize(
    "value",
    [float("nan"), "\ud800", "x" * 600_000],
    ids=["nan", "lone-surrogate", "oversized"],
)
def test_results_the_app_could_not_read_are_refused(value: object) -> None:
    with pytest.raises(supervisor.BadReplyError):
        supervisor.Output().emit(result={"index": 0, "value": value})


def test_the_total_output_is_limited(capsys: pytest.CaptureFixture[str]) -> None:
    output = supervisor.Output()
    output.emit(result={"value": "x" * 300_000})
    with pytest.raises(supervisor.BadReplyError):
        output.emit(result={"value": "x" * 300_000})
    assert len(capsys.readouterr().out) < supervisor.MAX_OUTPUT_BYTES


def test_a_reply_cannot_set_other_fields() -> None:
    results: list[dict[str, Any]] = []
    supervisor.supervise(
        payload={**LOAD, "cases": [{"index": 4, "function": "f", "args": {}}]},
        ask=lambda request: {
            "status": "ok",
            "stdout": "",
            "index": 0,
            "loadFailed": True,
        },
        emit=results.append,
    )
    assert results == [{"index": 4, "status": "ok", "stdout": ""}]


@pytest.mark.skipif(
    sys.platform == "linux",
    reason="Linux has the call",
)
def test_protection_never_fails_silently() -> None:
    with pytest.raises((OSError, AttributeError)):
        supervisor.protect()
