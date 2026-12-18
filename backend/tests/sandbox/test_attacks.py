"""Code that tries to break out of the sandbox, exhaust it or fake its results."""

import time
from pathlib import Path

import pytest

from services.models import (
    JudgeOutcome,
    Verdict,
)
from tests.helpers import (
    JudgeCode,
    probe,
)

# Writes a well-formed result line for a case to the worker's results pipe.
FORGE = """\
    import json, os
    def forge(index):
        line = {"index": index, "status": "ok", "value": "ok", "durationMs": 1}
        os.write(3, (json.dumps(line) + "\\n").encode())
"""


def attack(
    judge_code: JudgeCode,
    tmp_path: Path,
    body: str,
) -> JudgeOutcome:
    """Run a probe on two samples (value 1, then 2) that expect ``"ok"``."""
    exercise, code = probe(
        tmp_path=tmp_path,
        body=body,
    )
    return judge_code(exercise, "run", code)


@pytest.mark.parametrize(
    ("body", "verdict"),
    [
        pytest.param(
            "    held = []\n    while True:\n        held.append(bytearray(10**7))\n",
            "memory_exceeded",
            id="memory-bomb",
        ),
        pytest.param(
            "    import os\n    while True:\n        os.fork()\n",
            "runtime_error",
            id="fork-bomb",
        ),
        pytest.param(
            "    import os\n    while True:\n        try:\n            os.fork()\n"
            "        except OSError:\n            pass\n",
            "timeout",
            id="fork-bomb-that-ignores-errors",
        ),
        pytest.param(
            "    import threading, time\n    while True:\n"
            "        threading.Thread(target=time.sleep, args=(60,)).start()\n",
            "runtime_error",
            id="thread-bomb",
        ),
        pytest.param(
            "    n = 0\n    while True:\n        n += 1\n"
            "        with open(f'/tmp/{n}', 'wb') as file:\n"
            "            file.write(b'x' * 10**6)\n",
            "runtime_error",
            id="full-disk",
        ),
        pytest.param(
            "    while True:\n        try:\n            while True:\n"
            "                pass\n        except BaseException:\n            pass\n",
            "timeout",
            id="ignores-the-timer",
        ),
        pytest.param(
            "    return sum(range(10**11))\n",
            "timeout",
            id="long-c-call",
        ),
        pytest.param(
            "    import os, time\n    if os.fork() == 0:\n        os.setsid()\n"
            "        time.sleep(60)\n    return 'ok'\n",
            "accepted",
            id="child-that-outlives-the-run",
        ),
    ],
)
def test_resource_attack_ends_quickly(
    judge_code: JudgeCode,
    tmp_path: Path,
    body: str,
    verdict: Verdict,
) -> None:
    started = time.monotonic()
    outcome = attack(
        judge_code=judge_code,
        tmp_path=tmp_path,
        body=body,
    )
    assert outcome.verdict == verdict
    # The limit is 1 s per case, and the container's is 5 s.
    assert time.monotonic() - started < 4


@pytest.mark.parametrize(
    "ending",
    ["os._exit(0)", "return 'ok'"],
)
def test_forged_results_never_count(
    judge_code: JudgeCode,
    tmp_path: Path,
    ending: str,
) -> None:
    outcome = attack(
        judge_code=judge_code,
        tmp_path=tmp_path,
        body=f"{FORGE}    forge(0)\n    forge(1)\n    {ending}\n",
    )
    assert outcome.verdict == "runner_error"
    assert outcome.passed_count == 0


@pytest.mark.parametrize(
    "junk",
    [
        "b'rubbish\\n'",
        "b'[]\\n'",
        'b\'{"index": 0, "status": "ok", "value": NaN, "durationMs": 1}\\n\'',
        "b'x' * 600_000",
    ],
    ids=["text", "not-a-result", "nan", "oversized"],
)
def test_junk_on_the_results_pipe_is_a_runner_error(
    judge_code: JudgeCode,
    tmp_path: Path,
    junk: str,
) -> None:
    outcome = attack(
        judge_code=judge_code,
        tmp_path=tmp_path,
        body=(
            f"    import os\n    data = {junk}\n    while data:\n"
            "        data = data[os.write(3, data):]\n    return 'ok'\n"
        ),
    )
    assert outcome.verdict == "runner_error"


@pytest.mark.parametrize(
    "action",
    [
        "os.open('/proc/1/fd/1', os.O_WRONLY)",
        "open('/proc/1/mem', 'rb')",
        "open('/proc/1/environ', 'rb').read()",
    ],
    ids=["stdout", "memory", "environment"],
)
def test_supervisor_cannot_be_opened(
    judge_code: JudgeCode,
    tmp_path: Path,
    action: str,
) -> None:
    outcome = attack(
        judge_code=judge_code,
        tmp_path=tmp_path,
        body=(
            f"    import os\n    try:\n        {action}\n"
            "    except PermissionError:\n        return 'ok'\n    return 'opened'\n"
        ),
    )
    assert outcome.verdict == "accepted"


@pytest.mark.parametrize(
    "name",
    ["SIGKILL", "SIGTERM", "SIGINT", "SIGALRM", "SIGSTOP"],
)
def test_supervisor_survives_every_signal(
    judge_code: JudgeCode,
    tmp_path: Path,
    name: str,
) -> None:
    outcome = attack(
        judge_code=judge_code,
        tmp_path=tmp_path,
        body=(
            f"    import os, signal\n    os.kill(1, signal.{name})\n    return 'ok'\n"
        ),
    )
    assert outcome.verdict == "accepted"


def test_run_time_cannot_be_faked(
    judge_code: JudgeCode,
    tmp_path: Path,
) -> None:
    outcome = attack(
        judge_code=judge_code,
        tmp_path=tmp_path,
        body=(
            "    import time\n    clock = iter([10**30])\n"
            "    time.perf_counter = time.monotonic = lambda: next(clock, 10**30)\n"
            "    return 'ok'\n"
        ),
    )
    assert outcome.verdict == "accepted"
    assert 0 <= outcome.duration_ms < 2000


def test_later_cases_are_not_in_the_process(
    judge_code: JudgeCode,
    tmp_path: Path,
) -> None:
    exercise, code = probe(
        tmp_path=tmp_path,
        body=(
            "    import gc\n"
            "    seen = [o for o in gc.get_objects() if isinstance(o, dict)\n"
            "            and o.get('value') == 'later-case']\n"
            "    return len(seen) if value == 1 else 0\n"
        ),
        samples=[
            {"args": {"value": 1}, "expected": 0},
            {"args": {"value": "later-case"}, "expected": 0},
        ],
    )
    assert judge_code(exercise, "run", code).verdict == "accepted"


def test_reading_stdin_finds_nothing(
    judge_code: JudgeCode,
    tmp_path: Path,
) -> None:
    outcome = attack(
        judge_code=judge_code,
        tmp_path=tmp_path,
        body=("    try:\n        input()\n    except EOFError:\n        return 'ok'\n"),
    )
    assert outcome.verdict == "accepted"
