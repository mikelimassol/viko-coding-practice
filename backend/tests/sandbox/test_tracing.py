"""Dry runs see what the real solution does."""

from pathlib import Path

from authoring.dry_runs import build_dry_runs
from runner_service.docker_sandbox import DockerSandbox
from services.catalog import load_catalog
from services.models import DryRunText
from tests.helpers import write_exercise

SOLUTION = """\
class Box:
    def __init__(self):
        self.items = []

    def put(self, item):
        count = len(self.items)
        self.items.append(item)
        return count

    def each(self):
        yield from self.items

    def fail(self):
        self.items.append(None)
        raise ValueError("full")
"""
DRY_RUN = """\
LINES = "self.items.append(item)", "self.items.append(None)", "return"


def dry_run(script):
    answer, seen = [], []
    for step in play(script, answer, *LINES):
        put = [note for note in step.notes if note.function != "__init__"]
        notes = [f"{note.line} {note.function}" for note in put]
        seen.append(f"{step.line}: {step.value!r} {notes}")
    cost = draw.cost("O(1)", "One step.", "O(1)", "One box.")
    return answer, [draw.idea(*seen), cost, draw.remember("Done.")]
"""


TWO = """\
def double(value):
    return 2 * value


def half(value):
    return value // 2
"""
TWO_DRY_RUN = """\
def dry_run(function, value):
    cost = draw.cost("O(1)", "One step.", "O(1)", "One number.")
    answer = double(value) if function == "double" else half(value)
    return answer, [draw.idea(function), cost, draw.remember("Done.")]
"""


def test_the_script_is_told_which_function_the_sample_calls(
    sandbox: DockerSandbox,
    tmp_path: Path,
) -> None:
    cases = [
        {"args": {"value": 4}, "expected": 8},
        {"function": "half", "args": {"value": 4}, "expected": 2},
        {"args": {"value": 5}, "expected": 10},
    ]
    folder = write_exercise(
        root=tmp_path,
        slug="two",
        entrypoint="double",
        exports=["double", "half"],
        starter=TWO,
        solution=TWO,
        samples=cases[:2],
        hidden=cases,
    )
    (folder / "_authoring").mkdir()
    (folder / "_authoring" / "dry_run.py").write_text(data=TWO_DRY_RUN)
    built = build_dry_runs(
        folder=folder,
        exercise=load_catalog(root=tmp_path).get(slug="two"),
        sandbox=sandbox,
    )
    assert len(built) == 2


def test_a_script_is_played_with_notes(
    sandbox: DockerSandbox,
    tmp_path: Path,
) -> None:
    script = [
        {"run": "box = Box()"},
        {"run": "box.put(7)", "expected": 0},
        {"run": "box.items", "expected": [7]},
        {"run": "box.items.append(8)"},
        {"run": "sum(box.each())", "expected": 15},
        {"run": "box.fail()", "error": {"type": "ValueError", "message": "full"}},
        {"run": "box.gone", "error": {"type": "AttributeError", "message": None}},
    ]
    folder = write_exercise(
        root=tmp_path,
        slug="box",
        entrypoint="Box",
        exports=["Box"],
        starter="class Box:\n    pass\n",
        solution=SOLUTION,
        samples=[{"script": script}, {"script": script[:2]}],
        hidden=[{"script": script[:2]}] * 3,
    )
    (folder / "_authoring").mkdir()
    (folder / "_authoring" / "dry_run.py").write_text(data=DRY_RUN)
    dry_run = build_dry_runs(
        folder=folder,
        exercise=load_catalog(root=tmp_path).get(slug="box"),
        sandbox=sandbox,
    )[0]
    texts = [
        figure.text
        for figure in dry_run.sections[0].figures
        if isinstance(figure, DryRunText)
    ]
    assert texts == [
        "box = Box(): None []",
        "box.put(7): 0 ['self.items.append(item) put', 'return put']",
        "box.items: [7] []",
        "box.items.append(8): None []",
        "sum(box.each()): 15 ['return each']",
        "box.fail(): ValueError('full') ['self.items.append(None) fail']",
        "box.gone: AttributeError(\"'Box' object has no attribute 'gone'\") []",
    ]
