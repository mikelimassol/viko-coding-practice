"""The authoring tools build a loadable exercise in the real runner container."""

from pathlib import Path

from authoring.build import build_cases
from runner_service.docker_sandbox import DockerSandbox
from services.catalog import load_catalog
from tests.helpers import write_exercise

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
