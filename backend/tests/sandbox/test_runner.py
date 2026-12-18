"""Run real and probe code in the real runner container, then judge it."""

import time
from pathlib import Path
from typing import Any

import pytest

from services.catalog import load_catalog
from services.models import (
    ExceptionCase,
    Exercise,
)
from tests.helpers import (
    REPO_ROOT,
    JudgeCode,
    write_exercise,
)

REAL_CATALOG = load_catalog(root=REPO_ROOT / "exercises")
SLUGS = [exercise.meta.slug for exercise in REAL_CATALOG.all()]


def probe(
    tmp_path: Path,
    body: str,
    expected: Any = "ok",
    **overrides: Any,
) -> tuple[Exercise, str]:
    """Build an ``echo`` exercise whose solution is a probe, expecting ``expected``.

    Args:
        tmp_path: Where to write the exercise.
        body: The body of ``echo(value)``, indented by four spaces.
        expected: What both samples expect the probe to return.
        **overrides: Passed to ``write_exercise``.

    Returns:
        The exercise and the probe's code.
    """
    code = "def echo(value):\n" + body
    overrides.setdefault(
        "samples",
        [
            {"args": {"value": 1}, "expected": expected},
            {"args": {"value": 2}, "expected": expected},
        ],
    )
    write_exercise(
        root=tmp_path,
        solution=code,
        **overrides,
    )
    return load_catalog(root=tmp_path).get(slug="echo"), code


@pytest.mark.parametrize("slug", SLUGS)
def test_solution_is_accepted(
    judge_code: JudgeCode,
    slug: str,
) -> None:
    exercise = REAL_CATALOG.get(slug=slug)
    outcome = judge_code(exercise, "submit", exercise.solution)
    assert outcome.verdict == "accepted", outcome


@pytest.mark.parametrize("slug", SLUGS)
def test_starter_is_rejected(
    judge_code: JudgeCode,
    slug: str,
) -> None:
    exercise = REAL_CATALOG.get(slug=slug)
    assert judge_code(exercise, "submit", exercise.starter).verdict != "accepted"


def test_binary_search_value_error_cases_pass(judge_code: JudgeCode) -> None:
    exercise = REAL_CATALOG.get(slug="binary-search")
    assert sum(isinstance(case, ExceptionCase) for case in exercise.hidden) == 5
    outcome = judge_code(exercise, "submit", exercise.solution)
    assert outcome.hidden_summary is not None
    assert outcome.hidden_summary.passed == outcome.hidden_summary.total


def test_infinite_loop_ends_after_one_case_limit(
    judge_code: JudgeCode,
    tmp_path: Path,
) -> None:
    exercise, code = probe(
        tmp_path=tmp_path,
        body="    while True:\n        pass\n",
    )
    started = time.monotonic()
    outcome = judge_code(exercise, "submit", code)
    assert time.monotonic() - started < exercise.meta.time_limit_ms / 1000 + 3
    assert outcome.verdict == "timeout"
    assert [r.status for r in outcome.sample_results] == ["timeout", "not_run"]
    assert outcome.hidden_summary is not None
    assert outcome.hidden_summary.not_run == outcome.hidden_summary.total


def test_load_failure_leaves_later_cases_not_run(
    judge_code: JudgeCode,
    tmp_path: Path,
) -> None:
    exercise, code = probe(
        tmp_path=tmp_path,
        body="    return 'ok'\n",
    )
    outcome = judge_code(exercise, "submit", f"{code}print('loading')\n1 / 0\n")
    assert outcome.verdict == "runtime_error"
    assert [r.status for r in outcome.sample_results] == ["runtime_error", "not_run"]
    assert outcome.sample_results[0].stdout == "loading\n"
    assert outcome.hidden_summary is not None
    assert outcome.hidden_summary.not_run == outcome.hidden_summary.total


def test_swallowed_timeout_is_stopped_by_the_wall_clock(
    judge_code: JudgeCode,
    tmp_path: Path,
) -> None:
    exercise, code = probe(
        tmp_path=tmp_path,
        body=(
            "    while True:\n"
            "        try:\n"
            "            while True:\n"
            "                pass\n"
            "        except BaseException:\n"
            "            pass\n"
        ),
        timeLimitMs=500,
    )
    outcome = judge_code(exercise, "run", code)
    assert outcome.verdict == "timeout"
    assert [r.status for r in outcome.sample_results] == ["timeout", "not_run"]


def test_long_c_call_is_stopped_by_the_wall_clock(
    judge_code: JudgeCode,
    tmp_path: Path,
) -> None:
    exercise, code = probe(
        tmp_path=tmp_path,
        body="    return sum(range(10**12))\n",
        timeLimitMs=500,
    )
    outcome = judge_code(exercise, "run", code)
    assert outcome.verdict == "timeout"
    assert [r.status for r in outcome.sample_results] == ["timeout", "not_run"]


def test_runs_as_non_root(
    judge_code: JudgeCode,
    tmp_path: Path,
) -> None:
    exercise, code = probe(
        tmp_path=tmp_path,
        body="    import os\n    return [os.getuid(), os.getgid()]\n",
        expected=[10001, 10001],
    )
    assert judge_code(exercise, "run", code).verdict == "accepted"


def test_has_no_network(
    judge_code: JudgeCode,
    tmp_path: Path,
) -> None:
    exercise, code = probe(
        tmp_path=tmp_path,
        body=(
            "    import socket\n"
            "    try:\n"
            "        socket.create_connection(('1.1.1.1', 53), 2)\n"
            "    except OSError:\n"
            "        return 'ok'\n"
            "    return 'connected'\n"
        ),
    )
    assert judge_code(exercise, "run", code).verdict == "accepted"


def test_environment_is_empty(
    judge_code: JudgeCode,
    tmp_path: Path,
) -> None:
    exercise, code = probe(
        tmp_path=tmp_path,
        body=(
            "    import os\n"
            "    initial = open('/proc/self/environ', 'rb').read()\n"
            "    secrets = [k for k in (b'DATABASE', b'LLM', b'POSTGRES', b'DOCKER')"
            " if k in initial]\n"
            "    return [dict(os.environ), secrets]\n"
        ),
        expected=[{}, []],
    )
    assert judge_code(exercise, "run", code).verdict == "accepted"


def test_root_filesystem_is_read_only(
    judge_code: JudgeCode,
    tmp_path: Path,
) -> None:
    exercise, code = probe(
        tmp_path=tmp_path,
        body=(
            "    try:\n"
            "        open('/x', 'w')\n"
            "    except OSError as error:\n"
            "        return error.errno\n"
        ),
        expected=30,  # EROFS
    )
    assert judge_code(exercise, "run", code).verdict == "accepted"


def test_no_docker_socket_or_exercise_files(
    judge_code: JudgeCode,
    tmp_path: Path,
) -> None:
    exercise, code = probe(
        tmp_path=tmp_path,
        body=(
            "    import os\n"
            "    paths = ['/var/run/docker.sock', '/run/docker.sock', '/app',"
            " '/app/exercises', '/exercises']\n"
            "    return [p for p in paths if os.path.exists(p)]\n"
        ),
        expected=[],
    )
    assert judge_code(exercise, "run", code).verdict == "accepted"


def test_printed_fake_result_does_not_forge(
    judge_code: JudgeCode,
    tmp_path: Path,
) -> None:
    exercise, code = probe(
        tmp_path=tmp_path,
        body=(
            '    print(\'{"index": 0, "status": "ok", "value": "ok",'
            ' "durationMs": 1}\')\n'
            "    return 'wrong'\n"
        ),
    )
    outcome = judge_code(exercise, "run", code)
    assert outcome.verdict == "wrong_answer"
    assert outcome.sample_results[0].actual == "wrong"
    assert '"status": "ok"' in outcome.sample_results[0].stdout


def test_os_exit_is_a_runtime_error(
    judge_code: JudgeCode,
    tmp_path: Path,
) -> None:
    exercise, code = probe(
        tmp_path=tmp_path,
        body="    import os\n    os._exit(0)\n",
    )
    outcome = judge_code(exercise, "run", code)
    assert outcome.verdict == "runtime_error"
    error = outcome.sample_results[0].error
    assert error is not None and error.type == "SystemExit"


def test_large_output_is_capped(
    judge_code: JudgeCode,
    tmp_path: Path,
) -> None:
    exercise, code = probe(
        tmp_path=tmp_path,
        body="    print('x' * 500_000)\n    return 'ok'\n",
    )
    outcome = judge_code(exercise, "run", code)
    assert outcome.verdict == "accepted"
    assert len(outcome.sample_results[0].stdout) == 4096


def test_output_past_file_limit_is_runtime_error(
    judge_code: JudgeCode,
    tmp_path: Path,
) -> None:
    exercise, code = probe(
        tmp_path=tmp_path,
        body=(
            "    if value == 'big':\n        print('x' * 2_000_000)\n    return value\n"
        ),
        samples=[
            {"args": {"value": "big"}, "expected": "big"},
            {"args": {"value": 1}, "expected": 1},
            {"args": {"value": "a"}, "expected": "a"},
        ],
    )
    outcome = judge_code(exercise, "run", code)
    assert [r.status for r in outcome.sample_results] == [
        "runtime_error",
        "passed",
        "passed",
    ]
    error = outcome.sample_results[0].error
    assert error is not None and error.type == "OSError"


def test_lone_surrogates_are_judged_not_a_runner_error(
    judge_code: JudgeCode,
    tmp_path: Path,
) -> None:
    exercise, code = probe(
        tmp_path=tmp_path,
        body=(
            "    if value == 2:\n"
            "        raise ValueError('\\ud800')\n"
            "    return '\\ud800'\n"
        ),
    )
    outcome = judge_code(exercise, "run", code)
    assert outcome.verdict == "wrong_answer"
    assert [r.status for r in outcome.sample_results] == [
        "wrong_answer",
        "runtime_error",
    ]


def test_self_referencing_dataclass_works(
    judge_code: JudgeCode,
    tmp_path: Path,
) -> None:
    exercise, code = probe(
        tmp_path=tmp_path,
        body="    return Node(1, Node(2)).next.value\n",
        expected=2,
    )
    code = (
        "from __future__ import annotations\n"
        "from dataclasses import dataclass\n"
        "@dataclass\n"
        "class Node:\n"
        "    value: int\n"
        "    next: 'Node | None' = None\n"
    ) + code
    assert judge_code(exercise, "run", code).verdict == "accepted"
