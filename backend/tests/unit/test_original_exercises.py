"""Rules for the exercises written for this app, beyond what the catalog checks."""

from collections import Counter
from typing import Any

import pytest
from pydantic import TypeAdapter

from authoring.scaffold import class_comment
from main import EXERCISES_DIR
from services.catalog import (
    Catalog,
    load_catalog,
)
from services.models import (
    Exercise,
    Pattern,
    SampleCase,
    ValueCase,
)

# How many exercises we wrote per pattern. Each batch of PLAN.md §12 raises these.
ORIGINALS: dict[Pattern, int] = {
    "arrays-hashing": 8,
    "two-pointers": 6,
    "sliding-window": 5,
    "stack": 6,
    "binary-search": 6,
    "linked-lists": 8,
    "trees": 12,
    "tries": 3,
    "heaps": 5,
    "backtracking": 7,
    "graphs": 6,
    "advanced-graphs": 6,
    "dp-1d": 7,
    "dp-2d": 9,
    "greedy": 7,
    "intervals": 5,
    "math-geometry": 4,
    "bit-manipulation": 4,
}


@pytest.fixture
def catalog() -> Catalog:
    """The real exercises."""
    return load_catalog(root=EXERCISES_DIR)


@pytest.fixture
def originals(catalog: Catalog) -> list[Exercise]:
    """The exercises written for this app."""
    return [exercise for exercise in catalog.all() if exercise.meta.source is None]


def shown(value: Any) -> str:
    """Write a value as an example shows it, like ``python`` in the frontend."""
    if isinstance(value, dict) and "$list" in value:
        nodes = [shown(value=item) for item in value["$list"]]
        if "$cycleAt" in value:
            nodes.append(f"(back to node {value['$cycleAt'] + 1})")
        elif len(nodes) == 1:
            nodes.append("None")
        return " → ".join(nodes) or "None"
    if isinstance(value, dict) and "$tree" in value:
        return f"tree {value['$tree']}" if value["$tree"] else "None"
    if isinstance(value, list):
        return f"[{', '.join(shown(value=item) for item in value)}]"
    return repr(value)


def example_of(
    case: SampleCase,
    entrypoint: str,
) -> tuple[str, str]:
    """Write a sample as an example: a call, or a script up to its last check."""
    if isinstance(case, ValueCase):
        call = f"{entrypoint}({', '.join(map(shown, case.args.values()))})"
        return call, shown(value=case.expected)
    last = max(index for index, step in enumerate(case.script) if step.checks_value)
    lines = [step.run for step in case.script[: last + 1]]
    return "\n".join(lines), shown(value=case.script[last].expected)


@pytest.mark.parametrize(
    ("case", "example"),
    [
        (
            {"args": {"a": {"$list": [1, 2]}, "k": 3}, "expected": {"$list": [2]}},
            ("f(1 → 2, 3)", "2 → None"),
        ),
        (
            {"args": {"a": {"$list": [1, 2], "$cycleAt": 0}}, "expected": None},
            ("f(1 → 2 → (back to node 1))", "None"),
        ),
        (
            {"args": {"a": [{"$tree": [1, None, 2]}]}, "expected": "x"},
            ("f([tree [1, None, 2]])", "'x'"),
        ),
        (
            {
                "script": [
                    {"run": "s = S()"},
                    {"run": "s.pop()", "expected": 1},
                    {"run": "s.pop()", "error": {"type": "E", "message": None}},
                ]
            },
            ("s = S()\ns.pop()", "1"),
        ),
    ],
)
def test_examples_show_lists_trees_and_scripts(
    case: dict[str, Any],
    example: tuple[str, str],
) -> None:
    adapter: TypeAdapter[SampleCase] = TypeAdapter(SampleCase)
    sample = adapter.validate_python(case)
    assert (
        example_of(
            case=sample,
            entrypoint="f",
        )
        == example
    )


def test_examples_are_the_samples(originals: list[Exercise]) -> None:
    for exercise in originals:
        samples = [
            example_of(
                case=case,
                entrypoint=exercise.meta.entrypoint,
            )
            for case in exercise.samples
        ]
        examples = [
            (example.input, example.output) for example in exercise.meta.examples
        ]
        # Either quote will do, in the examples and in script lines.
        assert str(examples).replace('"', "'") == str(samples).replace('"', "'"), (
            exercise.meta.slug
        )


def test_starters_show_the_support_classes(originals: list[Exercise]) -> None:
    for exercise in originals:
        for name in exercise.meta.support:
            comment = class_comment(
                name=name,
                source=exercise.support[name],
            )
            assert comment in exercise.starter, exercise.meta.slug


def test_every_pattern_has_its_originals(originals: list[Exercise]) -> None:
    counts = Counter(exercise.meta.pattern for exercise in originals)
    assert counts == ORIGINALS


def test_originals_are_complete(originals: list[Exercise]) -> None:
    for exercise in originals:
        slug = exercise.meta.slug
        assert exercise.meta.constraints, slug
        assert "TODO" not in exercise.prompt + exercise.solution, slug
        # The page shows constraints as plain text.
        assert not any("`" in line for line in exercise.meta.constraints), slug


def test_originals_come_before_the_imported_exercises(
    catalog: Catalog,
    originals: list[Exercise],
) -> None:
    assert catalog.all()[: len(originals)] == originals
