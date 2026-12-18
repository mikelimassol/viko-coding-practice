"""Rules for the exercises written for this app, beyond what the catalog checks."""

import ast

import pytest

from main import EXERCISES_DIR
from services.catalog import load_catalog
from services.models import Exercise

ORIGINALS = [
    exercise
    for exercise in load_catalog(root=EXERCISES_DIR).all()
    if exercise.meta.source is None
]


@pytest.mark.parametrize(
    "exercise",
    ORIGINALS,
    ids=lambda exercise: exercise.meta.slug,
)
def test_examples_are_the_samples(exercise: Exercise) -> None:
    shown = []
    for example in exercise.meta.examples:
        call = ast.parse(
            source=example.input,
            mode="eval",
        ).body
        assert isinstance(call, ast.Call)
        assert ast.unparse(call.func) == exercise.meta.entrypoint
        shown.append(
            (
                [ast.literal_eval(argument) for argument in call.args],
                ast.literal_eval(example.output),
            )
        )
    assert shown == [
        (list(case.args.values()), case.expected) for case in exercise.samples
    ]


@pytest.mark.parametrize(
    "exercise",
    ORIGINALS,
    ids=lambda exercise: exercise.meta.slug,
)
def test_original_is_complete(exercise: Exercise) -> None:
    assert exercise.meta.pattern is not None
    assert exercise.meta.constraints
    assert "TODO" not in exercise.prompt + exercise.solution


def test_originals_come_before_the_imported_exercises() -> None:
    first = load_catalog(root=EXERCISES_DIR).all()[: len(ORIGINALS)]
    assert first == ORIGINALS
