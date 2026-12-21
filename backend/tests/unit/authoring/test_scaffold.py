"""The scaffold creates a folder that only lacks its content."""

import ast
import json
import shutil
from pathlib import Path

import pytest

from authoring.exceptions import AuthoringError
from authoring.models import (
    GeneratedCases,
    ScriptInput,
)
from authoring.scaffold import scaffold
from main import EXERCISES_DIR
from services.explanation import read_explanation
from services.models import ExerciseMeta
from services.syntax import check_syntax


def test_creates_every_file_the_author_fills_in(tmp_path: Path) -> None:
    folder = scaffold(
        root=tmp_path,
        slug="top-k-tags",
        pattern="heaps",
    )
    assert sorted(
        str(path.relative_to(folder)) for path in folder.rglob("*") if path.is_file()
    ) == [
        "_authoring/brute.py",
        "_authoring/generate.py",
        "exercise.json",
        "explanation.md",
        "prompt.md",
        "solution.py",
        "starter.py",
    ]
    assert "## Idea\n\nTODO" in read_explanation(folder=folder)
    meta = json.loads((folder / "exercise.json").read_text())
    assert (meta["title"], meta["entrypoint"]) == ("Top K Tags", "top_k_tags")
    assert (meta["pattern"], meta["source"]) == ("heaps", None)
    meta["topics"] = ["heaps"]
    ExerciseMeta.model_validate(obj=meta)
    for path in folder.rglob("*.py"):
        assert check_syntax(code=path.read_text()) is None


def test_originals_sort_by_pattern_before_the_imported_exercises(
    tmp_path: Path,
) -> None:
    orders = []
    for slug, pattern in (("a", "arrays-hashing"), ("b", "bit-manipulation")):
        folder = scaffold(
            root=tmp_path,
            slug=slug,
            pattern=pattern,
        )
        orders.append(json.loads((folder / "exercise.json").read_text())["order"])
    assert orders == [1, 18]


@pytest.mark.parametrize(
    ("slug", "pattern", "message"),
    [
        ("Top_K", "heaps", "Top_K"),
        ("2-sum", "heaps", "2-sum"),
        ("top-k", "cooking", "cooking"),
        ("taken", "heaps", "already exists"),
    ],
)
def test_refuses_a_bad_request(
    tmp_path: Path,
    slug: str,
    pattern: str,
    message: str,
) -> None:
    (tmp_path / "taken").mkdir()
    with pytest.raises(AuthoringError) as caught:
        scaffold(
            root=tmp_path,
            slug=slug,
            pattern=pattern,
        )
    assert message in str(caught.value)
    assert [path.name for path in tmp_path.iterdir()] == ["taken"]


def test_a_class_exercise_starts_from_a_class_and_scripts(tmp_path: Path) -> None:
    folder = scaffold(
        root=tmp_path,
        slug="lru-session-cache",
        pattern="linked-lists",
        is_class=True,
    )
    meta = json.loads((folder / "exercise.json").read_text())
    assert meta["exports"] == ["LruSessionCache"]
    for name in ("starter.py", "solution.py", "_authoring/brute.py"):
        (definition,) = [
            node
            for node in ast.parse((folder / name).read_text()).body
            if isinstance(node, ast.ClassDef)
        ]
        assert definition.name == "LruSessionCache"
    scope: dict[str, object] = {}
    exec((folder / "_authoring/generate.py").read_text(), scope)
    generate = scope["generate"]
    assert callable(generate)
    cases = GeneratedCases.model_validate(obj=generate("seed"))
    assert all(isinstance(case, ScriptInput) for case in cases.samples)


def test_a_support_class_is_shown_as_a_comment(tmp_path: Path) -> None:
    shutil.copytree(
        src=EXERCISES_DIR / "_support",
        dst=tmp_path / "_support",
    )
    folder = scaffold(
        root=tmp_path,
        slug="reverse-playlist",
        pattern="linked-lists",
        support=["linked_list"],
    )
    starter = (folder / "starter.py").read_text()
    assert starter.startswith(
        "# class ListNode:\n"
        "#     def __init__(self, val=0, next=None):\n"
        "#         self.val = val\n"
        "#         self.next = next\n"
    )
    assert json.loads((folder / "exercise.json").read_text())["support"] == [
        "linked_list"
    ]
