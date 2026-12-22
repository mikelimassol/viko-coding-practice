"""Reading the dry runs of the samples."""

import json
from pathlib import Path
from typing import Any

import pytest

from exceptions import CatalogError
from services.catalog import load_catalog
from tests.helpers import write_exercise

DRY_RUN = {
    "sections": [
        {
            "title": "Look",
            "code": "return value",
            "figures": [{"type": "text", "text": "Hi"}],
        }
    ]
}


def _load(
    root: Path,
    data: Any,
) -> list[dict[str, Any]]:
    """Load an exercise with these dry runs.

    Args:
        root: The exercises directory.
        data: The contents of ``dry_run.json``.

    Returns:
        The loaded dry runs, as data.
    """
    folder = write_exercise(root=root)
    (folder / "dry_run.json").write_text(data=json.dumps(obj=data))
    exercise = load_catalog(root=root).get(slug="echo")
    return [dry_run.model_dump() for dry_run in exercise.dry_runs]


def test_the_dry_runs_are_loaded_with_their_exercise(tmp_path: Path) -> None:
    data = [DRY_RUN, DRY_RUN]
    loaded = _load(
        root=tmp_path,
        data=data,
    )
    assert loaded == data


@pytest.mark.parametrize(
    argnames=("data", "message"),
    argvalues=[
        ([DRY_RUN], "need one dry run per sample, 2, got 1"),
        ([DRY_RUN, {"sections": []}], "1.sections"),
        (
            [DRY_RUN, {"sections": [{"title": "Look", "figures": [{"type": "x"}]}]}],
            "1.sections.0.figures.0",
        ),
    ],
)
def test_wrong_dry_runs_stop_the_start(
    tmp_path: Path,
    data: Any,
    message: str,
) -> None:
    with pytest.raises(
        expected_exception=CatalogError,
        match=f"dry_run.json: {message}",
    ):
        _load(
            root=tmp_path,
            data=data,
        )


def test_a_file_that_is_not_json_stops_the_start(tmp_path: Path) -> None:
    folder = write_exercise(root=tmp_path)
    (folder / "dry_run.json").write_text(data="[")
    with pytest.raises(
        expected_exception=CatalogError,
        match="dry_run.json: Invalid JSON",
    ):
        load_catalog(root=tmp_path)


def test_the_builder_loads_an_exercise_with_outdated_dry_runs(tmp_path: Path) -> None:
    folder = write_exercise(root=tmp_path)
    (folder / "dry_run.json").write_text(data=json.dumps(obj=[DRY_RUN]))
    catalog = load_catalog(
        root=tmp_path,
        with_dry_runs=False,
    )
    assert catalog.get(slug="echo").dry_runs == []
