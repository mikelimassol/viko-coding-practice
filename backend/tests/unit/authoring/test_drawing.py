"""The shortcuts that dry runs draw with."""

import pytest

from authoring import drawing
from authoring.drawing import draw


def test_cells_take_their_colour_by_position() -> None:
    cells = draw.cells(
        [7, 8, 9],
        tone="grey",
        strike=[2],
        notes={0: "left"},
        blue=[0, 1],
        red=[1],
    )
    assert [cell["tone"] for cell in cells] == ["blue", "red", "grey"]
    assert [cell["strike"] for cell in cells] == [False, False, True]
    assert [cell["note"] for cell in cells] == ["left", "", ""]


def test_block_copies_a_statement_or_a_range(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        target=drawing,
        name="SOLUTION",
        value="def f(n):\n    a = 1\n    while n:\n        n -= 1\n    return a\n",
    )
    assert draw.block("while n:") == "while n:\n    n -= 1"
    assert draw.block("a = 1", "while n:") == "a = 1\nwhile n:"
    with pytest.raises(expected_exception=ValueError):
        draw.block("for n in a:")
