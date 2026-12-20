"""Catalog loading, validation and search."""

import json
from pathlib import Path
from typing import Any

import pytest

from exceptions import (
    CatalogError,
    ExerciseNotFoundError,
)
from main import EXERCISES_DIR
from services.catalog import (
    defined_names,
    load_catalog,
)
from services.models import ExceptionCase
from tests.helpers import write_exercise

VALUE = {"args": {"value": 1}, "expected": 1}
RAISES = {"args": {"value": 1}, "error": {"type": "ValueError", "message": None}}


def test_loads_every_real_exercise() -> None:
    catalog = load_catalog(root=EXERCISES_DIR)
    sources = [exercise.meta.source for exercise in catalog.all()]
    assert len([source for source in sources if source]) == 84
    assert len([source for source in sources if source is None]) == 114
    assert catalog.get(slug="binary-search").meta.exports == ["find"]


def test_skips_underscore_and_dot_folders(tmp_path: Path) -> None:
    write_exercise(root=tmp_path)
    (tmp_path / "_support").mkdir()
    (tmp_path / ".cache").mkdir()
    assert [e.meta.slug for e in load_catalog(root=tmp_path).all()] == ["echo"]


@pytest.mark.parametrize(
    ("overrides", "message"),
    [
        ({"topics": ["cooking"]}, "topics"),
        ({"pattern": None}, "pattern"),
        ({"support": ["graph"]}, "support"),
        ({"unknownField": 1}, "unknownField"),
        ({"exports": ["echo", "missing"]}, "missing"),
        ({"entrypoint": "nope"}, "entrypoint"),
        ({"samples": [VALUE]}, "samples"),
        ({"samples": [VALUE, RAISES]}, "samples"),
        ({"hidden": [VALUE, VALUE]}, "hidden"),
        ({"source": None, "hidden": [VALUE] * 7}, "need at least 8, got 7"),
        ({"hidden": [VALUE, VALUE, {**VALUE, "function": "nope"}]}, "function"),
        ({"timeLimitMs": 0}, "timeLimitMs"),
    ],
)
def test_rejects_invalid_exercise(
    tmp_path: Path,
    overrides: dict[str, Any],
    message: str,
) -> None:
    write_exercise(
        root=tmp_path,
        **overrides,
    )
    with pytest.raises(CatalogError) as caught:
        load_catalog(root=tmp_path)
    assert message in str(caught.value)
    assert any(
        name in str(caught.value)
        for name in ("exercise.json", "samples.json", "hidden.json", "starter.py")
    )


def test_rejects_slug_that_differs_from_folder(tmp_path: Path) -> None:
    folder = write_exercise(root=tmp_path)
    meta_path = folder / "exercise.json"
    meta = json.loads(meta_path.read_text())
    meta["slug"] = "other"
    meta_path.write_text(json.dumps(meta))
    with pytest.raises(
        CatalogError,
        match="exercise.json: slug",
    ):
        load_catalog(root=tmp_path)


def test_exception_hidden_case_is_accepted(tmp_path: Path) -> None:
    write_exercise(
        root=tmp_path,
        hidden=[VALUE, VALUE, RAISES],
    )
    exercise = load_catalog(root=tmp_path).get(slug="echo")
    assert len(exercise.cases(kind="run")) == 2
    assert len(exercise.cases(kind="submit")) == 5
    raising = exercise.hidden[2]
    assert isinstance(raising, ExceptionCase)
    assert exercise.function_for(case=raising) == "echo"


def test_search_filters(tmp_path: Path) -> None:
    write_exercise(
        root=tmp_path,
        slug="echo",
        order=1,
    )
    write_exercise(
        root=tmp_path,
        slug="sum-up",
        title="Summation",
        difficulty="hard",
        topics=["math"],
        pattern="greedy",
        order=2,
    )
    write_exercise(
        root=tmp_path,
        slug="walk",
        title="Walker",
        difficulty="medium",
        topics=["graphs"],
        pattern="graphs",
        order=3,
    )
    catalog = load_catalog(root=tmp_path)

    def slugs(**filters: Any) -> list[str]:
        args: dict[str, Any] = {
            "difficulty": None,
            "topic": None,
            "pattern": None,
            "q": None,
        }
        args.update(filters)
        return [e.meta.slug for e in catalog.search(**args)]

    assert slugs() == ["echo", "sum-up", "walk"]
    assert slugs(difficulty="hard") == ["sum-up"]
    assert slugs(topic="graphs") == ["walk"]
    assert slugs(pattern="greedy") == ["sum-up"]
    assert slugs(q="ECH") == ["echo"]


def test_get_unknown_slug_raises(tmp_path: Path) -> None:
    write_exercise(root=tmp_path)
    with pytest.raises(ExerciseNotFoundError):
        load_catalog(root=tmp_path).get(slug="nope")


def test_defined_names() -> None:
    source = "A = 1\nB, C = 1, 2\ndef f(): pass\nasync def g(): pass\nclass K: pass\n"
    assert defined_names(source=source) == {"A", "B", "C", "f", "g", "K"}
