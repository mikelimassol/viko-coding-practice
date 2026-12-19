"""The authoring tools build a loadable exercise in the real runner container."""

import shutil
from pathlib import Path

from authoring.build import build_cases
from runner_service.docker_sandbox import DockerSandbox
from services.catalog import load_catalog
from tests.helpers import (
    REPO_ROOT,
    JudgeCode,
    write_exercise,
)

SOLUTION = "def echo(value):\n    return value\n"
BRUTE = """\
def echo(value):
    while value == "large":
        pass
    return value
"""
GENERATE = """\
import random


def generate(seed):
    rng = random.Random(seed)
    return {
        "samples": [{"value": 1}, {"value": "a"}],
        "small": [{"value": rng.random()} for _ in range(7)],
        "large": [{"value": "large"}],
    }
"""


def test_builds_an_exercise_the_catalog_accepts(
    sandbox: DockerSandbox,
    tmp_path: Path,
) -> None:
    folder = write_exercise(
        root=tmp_path,
        solution=SOLUTION,
        source=None,
    )
    (folder / "_authoring").mkdir()
    (folder / "_authoring" / "brute.py").write_text(data=BRUTE)
    (folder / "_authoring" / "generate.py").write_text(data=GENERATE)
    report = build_cases(
        folder=folder,
        sandbox=sandbox,
    )
    assert (report.samples, report.hidden) == (2, 8)
    exercise = load_catalog(root=tmp_path).get(slug="echo")
    assert [case.model_dump()["args"] for case in exercise.samples] == [
        {"value": 1},
        {"value": "a"},
    ]
    assert exercise.hidden[-1].model_dump()["args"] == {"value": "large"}


FEED = """\
class Feed:
    def __init__(self):
        self.newest = None

    def post(self, item):
        self.newest = ListNode(item, self.newest)

    def top(self):
        if self.newest is None:
            raise IndexError("empty")
        return self.newest.val
"""
FEED_BRUTE = FEED.replace(
    "        self.newest = ListNode",
    "        while item == 'large':\n            pass\n        self.newest = ListNode",
)
FEED_GENERATE = """\
def script(items):
    posts = [f"feed.post({item!r})" for item in items]
    return {
        "script": [
            "feed = Feed()",
            {"raises": "feed.top()"},
            *posts,
            {"check": "feed.top()"},
            {"check": "feed.newest"},
        ]
    }


def generate(seed):
    return {
        "samples": [script([1]), script([1, 2])],
        "small": [script(range(n)) for n in range(1, 8)],
        "large": [script(["large"])],
    }
"""


def test_builds_a_class_exercise_that_uses_linked_lists(
    sandbox: DockerSandbox,
    judge_code: JudgeCode,
    tmp_path: Path,
) -> None:
    shutil.copytree(
        src=REPO_ROOT / "exercises" / "_support",
        dst=tmp_path / "_support",
    )
    folder = write_exercise(
        root=tmp_path,
        slug="feed",
        entrypoint="Feed",
        exports=["Feed"],
        support=["linked_list"],
        starter="class Feed:\n    pass\n",
        solution=FEED,
        source=None,
    )
    (folder / "_authoring").mkdir()
    (folder / "_authoring" / "brute.py").write_text(data=FEED_BRUTE)
    (folder / "_authoring" / "generate.py").write_text(data=FEED_GENERATE)
    build_cases(
        folder=folder,
        sandbox=sandbox,
    )
    exercise = load_catalog(root=tmp_path).get(slug="feed")
    assert exercise.samples[1].model_dump()["script"] == [
        {"run": "feed = Feed()"},
        {"run": "feed.top()", "error": {"type": "IndexError", "message": "empty"}},
        {"run": "feed.post(1)"},
        {"run": "feed.post(2)"},
        {"run": "feed.top()", "expected": 2},
        {"run": "feed.newest", "expected": {"$list": [2, 1]}},
    ]
    assert judge_code(exercise, "submit", FEED).verdict == "accepted"
    assert judge_code(exercise, "run", exercise.starter).verdict != "accepted"
