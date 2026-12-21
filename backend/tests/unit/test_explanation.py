"""Reading and checking the explanations of the solutions."""

from pathlib import Path

import pytest

from exceptions import CatalogError
from main import EXERCISES_DIR
from services.catalog import load_catalog
from services.explanation import SECTIONS
from tests.helpers import (
    EXPLANATION,
    write_exercise,
)


def test_the_explanation_is_loaded_with_its_exercise(tmp_path: Path) -> None:
    write_exercise(root=tmp_path)
    exercise = load_catalog(root=tmp_path).get(slug="echo")
    assert exercise.explanation == EXPLANATION


def test_every_real_explanation_is_written() -> None:
    exercises = load_catalog(root=EXERCISES_DIR).all()
    assert [e.meta.slug for e in exercises if "TODO" in e.explanation] == []


def test_a_missing_explanation_stops_the_start(tmp_path: Path) -> None:
    folder = write_exercise(root=tmp_path)
    (folder / "explanation.md").unlink()
    with pytest.raises(
        expected_exception=CatalogError,
        match="explanation.md: cannot read",
    ):
        load_catalog(root=tmp_path)


def test_an_unreadable_explanation_stops_the_start(tmp_path: Path) -> None:
    folder = write_exercise(root=tmp_path)
    (folder / "explanation.md").write_bytes(data=b"\xff")
    with pytest.raises(
        expected_exception=CatalogError,
        match="explanation.md: cannot read",
    ):
        load_catalog(root=tmp_path)


@pytest.mark.parametrize(
    argnames=("text", "message"),
    argvalues=[
        ("", "the sections must be"),
        ("Hello.\n\n" + EXPLANATION, "the sections must be"),
        (EXPLANATION.replace("## Complexity", "## Speed"), "the sections must be"),
        (EXPLANATION + "\n## Idea\n\nAgain.\n", "the sections must be"),
        (
            "\n".join(f"## {title}\n\nText.\n" for title in reversed(SECTIONS)),
            "the sections must be",
        ),
        (
            EXPLANATION.replace("About Complexity.", " "),
            "Complexity: is empty",
        ),
    ],
)
def test_a_wrong_explanation_stops_the_start(
    tmp_path: Path,
    text: str,
    message: str,
) -> None:
    folder = write_exercise(root=tmp_path)
    (folder / "explanation.md").write_text(data=text)
    with pytest.raises(CatalogError) as caught:
        load_catalog(root=tmp_path)
    assert "explanation.md" in str(caught.value)
    assert message in str(caught.value)
