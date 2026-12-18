"""Rules for the exercises written for this app, beyond what the catalog checks."""

import ast

import pytest

from main import EXERCISES_DIR
from services.catalog import (
    Catalog,
    load_catalog,
)
from services.models import (
    Exercise,
    ValueCase,
)


@pytest.fixture
def catalog() -> Catalog:
    """The real exercises."""
    return load_catalog(root=EXERCISES_DIR)


@pytest.fixture
def originals(catalog: Catalog) -> list[Exercise]:
    """The exercises written for this app."""
    return [exercise for exercise in catalog.all() if exercise.meta.source is None]


def test_examples_are_the_samples(originals: list[Exercise]) -> None:
    for exercise in originals:
        shown = []
        for example in exercise.meta.examples:
            call = ast.parse(
                source=example.input,
                mode="eval",
            ).body
            assert isinstance(call, ast.Call)
            assert ast.unparse(call.func) == exercise.meta.entrypoint
            arguments = [ast.literal_eval(argument) for argument in call.args]
            shown.append((arguments, ast.literal_eval(example.output)))
        assert shown == [
            (list(case.args.values()), case.expected)
            for case in exercise.samples
            if isinstance(case, ValueCase)
        ], exercise.meta.slug


def test_originals_are_complete(originals: list[Exercise]) -> None:
    for exercise in originals:
        slug = exercise.meta.slug
        assert exercise.meta.pattern is not None, slug
        assert exercise.meta.constraints, slug
        assert "TODO" not in exercise.prompt + exercise.solution, slug


def test_originals_come_before_the_imported_exercises(
    catalog: Catalog,
    originals: list[Exercise],
) -> None:
    assert catalog.all()[: len(originals)] == originals
