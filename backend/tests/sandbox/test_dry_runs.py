"""Every dry run is what its script draws, and reaches the expected answer."""

from pathlib import Path

import pytest

from authoring.dry_runs import build_dry_runs
from authoring.exceptions import AuthoringError
from main import EXERCISES_DIR
from runner_service.docker_sandbox import DockerSandbox
from services.catalog import load_catalog
from tests.helpers import write_exercise

CATALOG = load_catalog(root=EXERCISES_DIR)
DRAWN = [exercise.meta.slug for exercise in CATALOG.all() if exercise.dry_runs]


@pytest.mark.parametrize(
    argnames="slug",
    argvalues=DRAWN,
)
def test_the_committed_dry_run_is_up_to_date(
    sandbox: DockerSandbox,
    slug: str,
) -> None:
    exercise = CATALOG.get(slug=slug)
    built = build_dry_runs(
        folder=EXERCISES_DIR / slug,
        exercise=exercise,
        sandbox=sandbox,
    )
    assert built == exercise.dry_runs


@pytest.mark.parametrize(
    argnames=("body", "message"),
    argvalues=[
        ("return 5, [draw.section('A', draw.text('B'))]", "sample 1: .* ends with 5"),
        ("return value, []", "sample 1: sections"),
        ("return value", "sample 1: return"),
        (
            "return value, [draw.section('A', draw.text('B'))]",
            "sample 1: needs draw.idea first",
        ),
        (
            "return value, [draw.section('A', draw.row('B', []), code='return 7')]",
            "sample 1: A: solution.py has no 'return 7'",
        ),
        (
            "return value, [draw.section('A', draw.row('B', []))]",
            "sample 1: A: pictures need the code",
        ),
        (
            "return value, [draw.section('A', draw_graph('B', {}, []))]",
            "sample 1: A: pictures need the code",
        ),
        (
            "return value, 2 * [draw.section('A', draw.text(''), code='return value')]",
            "sample 1: A: shows the same code again",
        ),
    ],
)
def test_a_wrong_dry_run_is_refused(
    sandbox: DockerSandbox,
    tmp_path: Path,
    body: str,
    message: str,
) -> None:
    folder = write_exercise(root=tmp_path)
    (folder / "_authoring").mkdir()
    (folder / "_authoring" / "dry_run.py").write_text(
        data=f"def dry_run(value):\n    {body}\n"
    )
    with pytest.raises(
        expected_exception=AuthoringError,
        match=message,
    ):
        build_dry_runs(
            folder=folder,
            exercise=load_catalog(root=tmp_path).get(slug="echo"),
            sandbox=sandbox,
        )
