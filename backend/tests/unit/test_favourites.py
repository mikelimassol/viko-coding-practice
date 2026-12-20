"""The list of interview favourites."""

from pathlib import Path

import pytest

from exceptions import CatalogError
from main import EXERCISES_DIR
from services.catalog import load_catalog
from services.favourites import FILE_NAME
from tests.helpers import write_exercise


@pytest.fixture
def root(tmp_path: Path) -> Path:
    """An exercises directory with two exercises and no favourites yet."""
    for slug in ("echo", "walk"):
        write_exercise(
            root=tmp_path,
            slug=slug,
        )
    return tmp_path


def favourites(root: Path) -> list[str]:
    """Load the catalog and list the slugs that are favourites."""
    return [e.meta.slug for e in load_catalog(root=root).all() if e.favourite]


def test_marks_the_listed_exercises(root: Path) -> None:
    (root / FILE_NAME).write_text('["walk"]')
    assert favourites(root=root) == ["walk"]


def test_the_file_is_optional(root: Path) -> None:
    assert favourites(root=root) == []


@pytest.mark.parametrize(
    ("content", "reason"),
    [
        ('["nope", "echo"]', "no such exercise: nope"),
        ('["echo", "walk", "echo"]', "listed more than once: echo"),
        ('{"echo": true}', "valid array"),
        ('["echo", 1]', "item 1: .*valid string"),
        ('["echo"', "Invalid JSON"),
    ],
)
def test_an_invalid_list_stops_the_start(
    root: Path,
    content: str,
    reason: str,
) -> None:
    (root / FILE_NAME).write_text(content)
    with pytest.raises(
        CatalogError,
        match=rf"{FILE_NAME}.*{reason}",
    ):
        load_catalog(root=root)


def test_the_real_list_has_about_45_exercises() -> None:
    assert 40 <= len(favourites(root=EXERCISES_DIR)) <= 50
