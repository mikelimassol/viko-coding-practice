"""The scaffold creates a folder that only lacks its content."""

import json
from pathlib import Path

import pytest

from authoring.exceptions import AuthoringError
from authoring.scaffold import scaffold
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
        "prompt.md",
        "solution.py",
        "starter.py",
    ]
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
