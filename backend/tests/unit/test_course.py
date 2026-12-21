"""The essentials course: its file, its lessons and the progress through it."""

import json
from pathlib import Path
from typing import Any

import pytest

from exceptions import CatalogError
from main import EXERCISES_DIR
from services.catalog import (
    Catalog,
    load_catalog,
)
from services.course import (
    FILE_NAME,
    LESSONS_DIR,
    course_progress,
    load_course,
)
from services.models import Course
from tests.helpers import (
    LESSON,
    write_exercise,
)


@pytest.fixture
def root(tmp_path: Path) -> Path:
    """Three stack exercises, easy to hard, and one heap exercise."""
    for slug, pattern, difficulty in (
        ("brackets", "stack", "easy"),
        ("warmer", "stack", "medium"),
        ("billboard", "stack", "hard"),
        ("top-k", "heaps", "medium"),
    ):
        write_exercise(
            root=tmp_path,
            slug=slug,
            pattern=pattern,
            difficulty=difficulty,
        )
    (tmp_path / LESSONS_DIR).mkdir()
    for pattern in ("stack", "heaps"):
        (tmp_path / LESSONS_DIR / f"{pattern}.md").write_text(data=LESSON)
    return tmp_path


def _chapter(
    pattern: str,
    exercises: list[str],
) -> dict[str, Any]:
    """One chapter as course.json writes it, titled after its pattern."""
    return {
        "pattern": pattern,
        "title": pattern.title(),
        "exercises": exercises,
    }


def _write(
    root: Path,
    chapters: list[dict[str, Any]],
) -> None:
    """Write course.json with these chapters."""
    (root / FILE_NAME).write_text(data=json.dumps(obj={"chapters": chapters}))


def _load(root: Path) -> tuple[Course, Catalog]:
    """Load the catalog, then the course; return the course and the catalog."""
    catalog = load_catalog(root=root)
    return (
        load_course(
            root=root,
            catalog=catalog,
        ),
        catalog,
    )


VALID = [
    _chapter(
        pattern="stack",
        exercises=["brackets", "warmer", "billboard"],
    ),
    _chapter(
        pattern="heaps",
        exercises=["top-k"],
    ),
]


def test_the_course_keeps_the_chapters_lessons_and_order(root: Path) -> None:
    _write(
        root=root,
        chapters=VALID,
    )
    course, _ = _load(root=root)
    assert [chapter.pattern for chapter in course.chapters] == ["stack", "heaps"]
    assert course.chapters[0].slugs == ["brackets", "warmer", "billboard"]
    assert course.chapters[0].lesson == LESSON


def test_without_a_file_there_are_no_chapters(root: Path) -> None:
    course, _ = _load(root=root)
    assert course.chapters == []


STACK_ONLY = _chapter(
    pattern="stack",
    exercises=["brackets"],
)
UNKNOWN = [
    _chapter(
        pattern="stack",
        exercises=["brackets", "nope"],
    ),
]
TWICE = [
    STACK_ONLY,
    _chapter(
        pattern="heaps",
        exercises=["top-k", "brackets"],
    ),
]
WRONG_PATTERN = [
    _chapter(
        pattern="stack",
        exercises=["brackets", "top-k"],
    ),
]
EASIER_LATER = [
    _chapter(
        pattern="stack",
        exercises=["warmer", "brackets"],
    ),
]
TWO_CHAPTERS = [
    STACK_ONLY,
    _chapter(
        pattern="stack",
        exercises=["warmer"],
    ),
]
EMPTY_CHAPTER = [
    _chapter(
        pattern="stack",
        exercises=[],
    ),
]
UNKNOWN_PATTERN = [
    _chapter(
        pattern="queues",
        exercises=["brackets"],
    ),
]
EXTRA_KEY = [{**STACK_ONLY, "extra": 1}]


@pytest.mark.parametrize(
    argnames=("chapters", "reason"),
    argvalues=[
        (UNKNOWN, "no such exercise: nope"),
        (TWICE, "listed more than once: brackets"),
        (WRONG_PATTERN, "top-k is a heaps exercise, not stack"),
        (EASIER_LATER, "brackets is easier than the exercise before it in stack"),
        (TWO_CHAPTERS, "more than one chapter for: stack"),
        (EMPTY_CHAPTER, "chapters.0.exercises: List should have at least 1 item"),
        (UNKNOWN_PATTERN, "chapters.0.pattern: Input should be"),
        (EXTRA_KEY, "chapters.0.extra: Extra inputs are not permitted"),
    ],
    ids=[
        "unknown",
        "twice",
        "wrong-pattern",
        "easier-later",
        "two-chapters",
        "empty-chapter",
        "unknown-pattern",
        "extra-key",
    ],
)
def test_an_invalid_course_stops_the_start(
    root: Path,
    chapters: list[dict[str, Any]],
    reason: str,
) -> None:
    _write(
        root=root,
        chapters=chapters,
    )
    with pytest.raises(
        expected_exception=CatalogError,
        match=rf"{FILE_NAME}: {reason}",
    ):
        _load(root=root)


def test_invalid_json_stops_the_start(root: Path) -> None:
    (root / FILE_NAME).write_text(data='{"chapters": [')
    with pytest.raises(
        expected_exception=CatalogError,
        match=rf"{FILE_NAME}: Invalid JSON",
    ):
        _load(root=root)


def test_a_chapter_without_a_lesson_stops_the_start(root: Path) -> None:
    (root / LESSONS_DIR / "heaps.md").unlink()
    _write(
        root=root,
        chapters=VALID,
    )
    with pytest.raises(
        expected_exception=CatalogError,
        match=r"heaps\.md: cannot read",
    ):
        _load(root=root)


def test_a_lesson_needs_its_four_sections(root: Path) -> None:
    (root / LESSONS_DIR / "stack.md").write_text(data="## When to use it\n\nNow.\n")
    _write(
        root=root,
        chapters=VALID,
    )
    with pytest.raises(
        expected_exception=CatalogError,
        match=r"stack\.md: the sections must be",
    ):
        _load(root=root)


def test_progress_counts_solved_exercises_and_points_to_the_next(root: Path) -> None:
    _write(
        root=root,
        chapters=VALID,
    )
    course, catalog = _load(root=root)
    view = course_progress(
        course=course,
        catalog=catalog,
        statuses={
            "brackets": "solved",
            "warmer": "attempted",
            "top-k": "solved",
        },
    )
    stack, heaps = view.chapters
    assert [(e.slug, e.status) for e in stack.exercises] == [
        ("brackets", "solved"),
        ("warmer", "attempted"),
        ("billboard", "not_started"),
    ]
    assert (stack.solved, heaps.solved) == (1, 1)
    assert stack.exercises[1].title == "Echo"
    assert stack.exercises[2].difficulty == "hard"
    assert view.next is not None
    assert view.next.slug == "warmer"


def test_when_everything_is_solved_there_is_no_next(root: Path) -> None:
    _write(
        root=root,
        chapters=VALID,
    )
    course, catalog = _load(root=root)
    view = course_progress(
        course=course,
        catalog=catalog,
        statuses=dict.fromkeys(
            ["brackets", "warmer", "billboard", "top-k"],
            "solved",
        ),
    )
    assert view.next is None


def test_the_real_course_has_every_pattern_and_about_50_exercises() -> None:
    course, catalog = _load(root=EXERCISES_DIR)
    patterns = [chapter.pattern for chapter in course.chapters]
    assert sorted(patterns) == sorted({e.meta.pattern for e in catalog.all()})
    sizes = [len(chapter.slugs) for chapter in course.chapters]
    assert all(2 <= size <= 4 for size in sizes)
    assert 45 <= sum(sizes) <= 60
