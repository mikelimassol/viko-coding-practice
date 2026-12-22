"""Reading the dry runs of the samples."""

import json
from pathlib import Path
from typing import Any

import pytest

from exceptions import CatalogError
from main import EXERCISES_DIR
from services.catalog import load_catalog
from tests.helpers import (
    DRY_RUN,
    write_exercise,
)


def _graph(
    end: int,
    x: float = 0,
) -> dict[str, Any]:
    """Write a dry run with a graph of two boxes.

    Args:
        end: Where the line from the first box leads.
        x: The column of the first box.

    Returns:
        The dry run, as data.
    """
    figure = {
        "type": "graph",
        "label": "Map",
        "nodes": [{"text": "A", "x": x, "y": 0}, {"text": "B", "x": 1, "y": 0}],
        "edges": [{"start": 0, "end": end}],
    }
    return {"sections": [{"title": "Look", "figures": [figure]}]}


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


def test_every_real_exercise_has_dry_runs() -> None:
    folders = [path.parent for path in EXERCISES_DIR.glob(pattern="*/exercise.json")]
    assert folders
    assert [f.name for f in folders if not (f / "dry_run.json").exists()] == []


def test_missing_dry_runs_stop_the_start(tmp_path: Path) -> None:
    folder = write_exercise(root=tmp_path)
    (folder / "dry_run.json").unlink()
    with pytest.raises(
        expected_exception=CatalogError,
        match="dry_run.json: cannot read",
    ):
        load_catalog(root=tmp_path)


@pytest.mark.parametrize(
    argnames=("data", "message"),
    argvalues=[
        ([DRY_RUN], "need one dry run per sample, 2, got 1"),
        ([DRY_RUN, {"sections": []}], "1.sections"),
        (
            [DRY_RUN, {"sections": [{"title": "Look", "figures": [{"type": "x"}]}]}],
            "1.sections.0.figures.0",
        ),
        ([DRY_RUN, _graph(end=2)], "1.sections.0.figures.0.graph: .*no node 2"),
        ([DRY_RUN, _graph(end=0)], "1.sections.0.figures.0.graph: .*to itself"),
        ([DRY_RUN, _graph(end=1, x=-1)], "1.sections.0.figures.0.graph.nodes.0.x"),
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
