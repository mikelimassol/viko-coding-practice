"""Test values and script steps are written as the app's pages show them."""

from typing import Any

import pytest

from services.models import ScriptStep
from services.python_text import (
    call_text,
    show,
    step_text,
)


@pytest.mark.parametrize(
    argnames=("value", "text"),
    argvalues=[
        (None, "None"),
        (True, "True"),
        ("a'b", '"a\'b"'),
        ([1, [None, "x"]], "[1, [None, 'x']]"),
        ({"a": [1]}, "{'a': [1]}"),
        ({"__repr__": "Fraction(1, 2)"}, "Fraction(1, 2)"),
        ({"$list": [1, 2, 3]}, "1 → 2 → 3"),
        ({"$list": [7]}, "7 → None"),
        ({"$list": []}, "None"),
        ({"$list": [3, 0, 1], "$cycleAt": 1}, "3 → 0 → 1 → (back to node 2)"),
        ({"$tree": [1, None, 2]}, "tree [1, None, 2]"),
        ({"$tree": []}, "None"),
        ([{"$list": [1]}, {"$list": [2, 3]}], "[1 → None, 2 → 3]"),
    ],
)
def test_show_writes_values_as_the_ui_does(
    value: Any,
    text: str,
) -> None:
    assert show(value=value) == text


def test_a_call_lists_its_arguments_in_order() -> None:
    assert (
        call_text(
            function="find",
            args={"items": [1, 3], "value": 3},
        )
        == "find([1, 3], 3)"
    )


@pytest.mark.parametrize(
    argnames=("step", "text"),
    argvalues=[
        ({"run": "lst = LinkedList()"}, "lst = LinkedList()"),
        ({"run": "lst.pop()", "expected": 11}, "lst.pop()  # expected 11"),
        ({"run": "lst.peek()", "expected": None}, "lst.peek()  # expected None"),
        (
            {
                "run": "lst.pop()",
                "error": {"type": "IndexError", "message": "List is empty"},
            },
            "lst.pop()  # raises IndexError('List is empty')",
        ),
        (
            {"run": "f()", "error": {"type": "ValueError", "message": None}},
            "f()  # raises ValueError",
        ),
        (
            {"run": "f()", "error": {"type": "Exception", "message": None}},
            "f()  # raises any exception",
        ),
    ],
)
def test_a_step_says_what_it_should_give(
    step: dict[str, Any],
    text: str,
) -> None:
    assert step_text(step=ScriptStep.model_validate(obj=step)) == text
