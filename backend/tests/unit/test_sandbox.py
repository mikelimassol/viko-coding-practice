"""What is sent to the code runner, and for how long it may run."""

import json
from pathlib import Path
from typing import Any

from services.catalog import load_catalog
from services.models import Exercise
from services.sandbox import (
    build_payload,
    wall_clock_seconds,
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


def test_payload_has_no_expected_outputs(tmp_path: Path) -> None:
    exercise = exercise_of(
        tmp_path=tmp_path,
        hidden=[
            {"args": {"value": 1}, "expected": HIDDEN_SENTINEL},
            {"args": {"value": 2}, "error": {"type": HIDDEN_SENTINEL, "message": "m"}},
            {"args": {"value": HIDDEN_SENTINEL}, "expected": 3},
        ],
    )
    payload = build_payload(
        exercise=exercise,
        kind="submit",
        code="x = 1",
    )
    text = json.dumps(payload)
    assert text.count(HIDDEN_SENTINEL) == 1
    assert '"expected"' not in text and '"error"' not in text
    assert payload["cases"][4] == {
        "index": 4,
        "function": "echo",
        "args": {"value": HIDDEN_SENTINEL},
    }
    assert payload["code"] == "x = 1" and payload["timeLimitMs"] == 1000
    assert payload["support"] == {}


def test_run_payload_has_samples_only(tmp_path: Path) -> None:
    exercise = exercise_of(tmp_path=tmp_path)
    payload = build_payload(
        exercise=exercise,
        kind="run",
        code="",
    )
    assert [case["index"] for case in payload["cases"]] == [0, 1]
    assert HIDDEN_SENTINEL not in json.dumps(payload)


def test_wall_clock_is_capped_at_30_seconds(tmp_path: Path) -> None:
    many = exercise_of(
        tmp_path=tmp_path / "many",
        timeLimitMs=2000,
        hidden=[{"args": {"value": n}, "expected": n} for n in range(18)],
    )
    assert (
        wall_clock_seconds(
            exercise=many,
            kind="submit",
        )
        == 30
    )
    few = exercise_of(
        tmp_path=tmp_path / "few",
        timeLimitMs=2000,
    )
    assert (
        wall_clock_seconds(
            exercise=few,
            kind="run",
        )
        == 7
    )
