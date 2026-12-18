"""Tests for the converter that turns Exercism test methods into script cases."""

import importlib.util
from typing import Any

from main import EXERCISES_DIR

SPEC = importlib.util.spec_from_file_location(
    name="exercism_scripts",
    location=EXERCISES_DIR.parent / "scripts" / "exercism_scripts.py",
)
assert SPEC is not None
assert SPEC.loader is not None
exercism_scripts = importlib.util.module_from_spec(spec=SPEC)
SPEC.loader.exec_module(module=exercism_scripts)


def steps_of(
    body: str,
    slug: str = "thing",
    header: str = "from thing import Thing",
) -> list[dict[str, Any]]:
    """Convert one test method and return its steps."""
    lines = "\n".join(f"        {line}" for line in body.strip().splitlines())
    source = (
        f"{header}\n\nclass ThingTest(unittest.TestCase):\n"
        f"    def test_thing(self):\n{lines}\n"
        "    def check(self, actual, wanted):\n"
        "        self.assertEqual(actual.size, wanted)\n"
    )
    cases, skipped = exercism_scripts.script_cases(slug, source)
    assert skipped == []
    steps: list[dict[str, Any]] = cases[0]["script"]
    return steps


def test_assertions_become_expected_values() -> None:
    assert steps_of(
        body="""
thing = Thing()
thing.add(1)
self.assertEqual(thing.items(), (1, 2))
self.assertIsNone(thing.last())
self.assertIn(1, thing)
""",
    ) == [
        {"run": "thing = Thing()"},
        {"run": "thing.add(1)"},
        {"run": "thing.items()", "expected": [1, 2]},
        {"run": "thing.last()", "expected": None},
        {"run": "1 in thing", "expected": True},
    ]


def test_a_variable_named_like_the_module_is_kept() -> None:
    assert steps_of(
        body="""
thing = Thing()
self.assertEqual(thing.size(), 0)
""",
    )[1] == {"run": "thing.size()", "expected": 0}


def test_the_module_name_is_dropped_when_the_test_imports_the_module() -> None:
    assert steps_of(
        body="self.assertEqual(thing.size(thing.BIG), 0)",
        header="import thing",
    ) == [{"run": "size(BIG)", "expected": 0}]


def test_comparison_with_an_own_class_happens_in_the_step() -> None:
    assert steps_of(body="self.assertEqual(Thing(1), Thing(1))") == [
        {"run": "Thing(1) == Thing(1)", "expected": True},
    ]


def test_constants_move_into_the_expected_value() -> None:
    assert steps_of(
        body="""
wanted = ["a", "b"]
self.assertEqual(Thing().names(), wanted)
""",
    ) == [{"run": "Thing().names()", "expected": ["a", "b"]}]


def test_raises_uses_the_asserted_type_and_message() -> None:
    assert steps_of(
        body="""
thing = Thing()
with self.assertRaises(ValueError) as err:
    thing.pop()
raised = err.exception
self.assertEqual(type(raised), EmptyError)
self.assertEqual(err.exception.args[0], "empty")
""",
    )[1] == {
        "run": "thing.pop()",
        "error": {
            "type": "EmptyError",
            "message": "empty",
        },
    }


def test_helper_methods_are_replaced_by_their_body() -> None:
    assert steps_of(
        body="""
thing = Thing()
self.check(thing, 3)
""",
    )[1] == {"run": "thing.size", "expected": 3}


def test_loops_with_assertions_are_unrolled() -> None:
    steps = steps_of(
        body="""
thing = Thing()
for i in range(2):
    self.assertEqual(thing.next(), 5 - i)
""",
    )
    assert [step.get("expected") for step in steps] == [None, 5, 4]


def test_unsupported_statements_skip_the_test() -> None:
    cases, skipped = exercism_scripts.script_cases(
        "thing",
        "class T:\n    def test_x(self):\n        while True:\n            pass\n",
    )
    assert cases == []
    assert skipped == ["test_x: unsupported statement While"]


def test_a_raise_block_without_a_step_skips_the_test() -> None:
    cases, skipped = exercism_scripts.script_cases(
        "thing",
        "class T:\n    def test_x(self):\n        thing = Thing()\n"
        "        with self.assertRaises(ValueError):\n            'no step'\n",
    )
    assert cases == []
    assert skipped == ["test_x: nothing to raise"]
