"""Linked lists and trees as arguments and results in the real sandbox."""

import shutil
from pathlib import Path
from typing import Any

import pytest

from services.catalog import load_catalog
from services.models import Exercise
from tests.helpers import (
    REPO_ROOT,
    JudgeCode,
    write_exercise,
)

REVERSE = """\
def echo(value):
    before = None
    while value:
        value.next, before, value = before, value, value.next
    return before
"""
INVERT = """\
def echo(value):
    if value:
        value.left, value.right = echo(value.right), echo(value.left)
    return value
"""


def exercise_of(
    root: Path,
    cases: list[dict[str, Any]],
) -> Exercise:
    """Write an ``echo`` exercise with both support modules."""
    shutil.copytree(
        src=REPO_ROOT / "exercises" / "_support",
        dst=root / "_support",
    )
    write_exercise(
        root=root,
        support=["linked_list", "tree"],
        samples=cases,
        hidden=cases + cases,
    )
    return load_catalog(root=root).get(slug="echo")


def value_case(
    value: Any,
    expected: Any,
) -> dict[str, Any]:
    """Write one value case."""
    return {"args": {"value": value}, "expected": expected}


@pytest.mark.parametrize(
    ("code", "cases"),
    [
        (
            REVERSE,
            [
                value_case({"$list": [1, 2, 3]}, {"$list": [3, 2, 1]}),
                value_case({"$list": []}, None),
            ],
        ),
        (
            INVERT,
            [
                value_case(
                    {"$tree": [1, 2, 3, 4]}, {"$tree": [1, 3, 2, None, None, None, 4]}
                ),
                value_case({"$tree": []}, None),
            ],
        ),
        (
            "def echo(value):\n    return value.next\n",
            [
                value_case(
                    {"$list": [1, 2], "$cycleAt": 1}, {"$list": [2], "$cycleAt": 0}
                ),
                value_case({"$list": [1]}, None),
            ],
        ),
    ],
)
def test_a_right_solution_is_accepted_and_an_unchanged_value_is_not(
    judge_code: JudgeCode,
    tmp_path: Path,
    code: str,
    cases: list[dict[str, Any]],
) -> None:
    exercise = exercise_of(
        root=tmp_path,
        cases=cases,
    )
    assert judge_code(exercise, "submit", code).verdict == "accepted"
    unchanged = "def echo(value):\n    return value\n"
    outcome = judge_code(exercise, "run", unchanged)
    assert outcome.verdict == "wrong_answer"
    assert outcome.sample_results[0].actual == cases[0]["args"]["value"]


def test_an_endless_list_is_stopped(
    judge_code: JudgeCode,
    tmp_path: Path,
) -> None:
    case = value_case({"$list": [1]}, {"$list": [1]})
    code = """\
class Endless(ListNode):
    @property
    def next(self):
        return Endless(1)

    @next.setter
    def next(self, value):
        pass

def echo(value):
    return Endless(1)
"""
    outcome = judge_code(
        exercise_of(
            root=tmp_path,
            cases=[case, case],
        ),
        "run",
        code,
    )
    # Whichever limit it reaches first.
    assert outcome.verdict in ("timeout", "memory_exceeded")
