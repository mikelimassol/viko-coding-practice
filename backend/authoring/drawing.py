"""What an exercise's ``dry_run.py`` draws with, as the name ``draw``.

It is not imported: ``dry_runs.py`` puts its source in front of the author's, so it runs
in the sandbox and uses the standard library only. The figures are the JSON form of the
``DryRun`` models in ``services/models.py``.
"""

import ast
from collections.abc import (
    Iterable,
    Sequence,
)
from textwrap import dedent
from typing import Any

Data = dict[str, Any]
# The source of solution.py, which dry_runs.py fills in.
SOLUTION = ""
_MEANINGS = {
    "O(1)": "always the same, however large the input is",
    "O(log n)": "the input can double, and there is only one more step",
    "O(n)": "twice the input, twice as much",
    "O(n log n)": "a little more than twice as much for twice the input, as in sorting",
    "O(n²)": "twice the input, four times as much",
    "O(2ⁿ)": "one more item, twice as much, so it only works for small inputs",
}


class Draw:
    """Builders for the parts of a dry run. Each returns plain data."""

    @staticmethod
    def cell(
        text: object,
        tone: str = "plain",
        strike: bool = False,
        note: object = "",
    ) -> Data:
        """Draw one box, or one coloured word of a sum or a legend.

        Args:
            text: What it says.
            tone: ``plain``, ``grey``, ``blue``, ``green``, ``red`` or ``amber``.
            strike: Whether it is crossed out.
            note: A few small words under the box, such as ``left``.

        Returns:
            The cell.
        """
        return {
            "text": str(text),
            "tone": tone,
            "strike": strike,
            "note": str(note),
        }

    @staticmethod
    def cells(
        values: Iterable[object],
        tone: str = "plain",
        notes: dict[int, str] | None = None,
        strike: Iterable[int] = (),
        **tones: Iterable[int],
    ) -> list[Data]:
        """Draw a box for each value.

        Args:
            values: What the boxes say.
            tone: The colour of the boxes that ``tones`` does not name.
            notes: The words under some of the boxes, by position.
            strike: The positions that are crossed out.
            **tones: The positions of each colour. A later colour wins.

        Returns:
            The cells.
        """
        colours = {at: name for name, places in tones.items() for at in places}
        crossed = set(strike)
        return [
            Draw.cell(
                text=value,
                tone=colours.get(at, tone),
                strike=at in crossed,
                note=(notes or {}).get(at, ""),
            )
            for at, value in enumerate(values)
        ]

    @staticmethod
    def block(
        first: str,
        last: str | None = None,
    ) -> str:
        """Copy lines of the solution.

        Args:
            first: The first line, without its indentation.
            last: The last line. Without it, the whole statement is copied: a loop
                with its body, or a function.

        Returns:
            The lines, moved to the left margin.

        Raises:
            ValueError: If the solution has no such lines.
        """
        lines = SOLUTION.splitlines()
        stripped = [line.strip() for line in lines]
        start = stripped.index(first)
        if last is not None:
            end = stripped.index(last, start) + 1
        else:
            ends = [
                node.end_lineno or 0
                for node in ast.walk(ast.parse(SOLUTION))
                if isinstance(node, ast.stmt) and node.lineno == start + 1
            ]
            if not ends:
                raise ValueError(f"no statement starts with {first!r}")
            end = max(ends)
        return dedent("\n".join(lines[start:end]))

    @staticmethod
    def row(
        label: str,
        cells: list[Data],
        joiner: str = "",
        result: list[Data] | str = "",
    ) -> Data:
        """Draw boxes side by side: a list, a sum, a stack or a linked list.

        Args:
            label: What the row shows.
            cells: The boxes. None at all draws an empty row.
            joiner: A sign between the boxes, such as ``×`` or ``→``.
            result: Words under the row, such as ``30 × 4 = 120``.

        Returns:
            The figure.
        """
        return {
            "type": "row",
            "label": label,
            "cells": cells,
            "joiner": joiner,
            "result": [Draw.cell(result)]
            if isinstance(result, str) and result
            else result or [],
        }

    @staticmethod
    def grid(
        label: str,
        rows: list[list[Data]],
    ) -> Data:
        """Draw boxes in rows and columns.

        Args:
            label: What the grid shows.
            rows: The boxes, row by row.

        Returns:
            The figure.
        """
        return {"type": "grid", "label": label, "rows": rows}

    @staticmethod
    def tree(
        label: str,
        nodes: list[Data | None],
    ) -> Data:
        """Draw a binary tree from a list. ``draw_tree`` starts from its nodes.

        Args:
            label: What the tree shows.
            nodes: The boxes in the order of ``$tree``: level by level, with None for
                a missing child.

        Returns:
            The figure.
        """
        return {"type": "tree", "label": label, "nodes": nodes}

    @staticmethod
    def table(
        columns: list[str],
        rows: Sequence[Sequence[object]],
    ) -> Data:
        """Draw a table.

        Args:
            columns: The headings.
            rows: The values, row by row.

        Returns:
            The figure.
        """
        return {
            "type": "table",
            "columns": columns,
            "rows": [[str(value) for value in row] for row in rows],
        }

    @staticmethod
    def text(markdown: str) -> Data:
        """Write a paragraph.

        Args:
            markdown: The words.

        Returns:
            The figure.
        """
        return {"type": "text", "text": markdown}

    @staticmethod
    def code(text: str) -> Data:
        """Show a variable and its value, as a line of Python.

        Args:
            text: The code.

        Returns:
            The figure.
        """
        return {"type": "code", "text": text}

    @staticmethod
    def legend(**tones: str) -> Data:
        """Say what the colours mean.

        Args:
            **tones: The meaning of each colour, by its name.

        Returns:
            The figure.
        """
        cells = [Draw.cell(text=text, tone=tone) for tone, text in tones.items()]
        return {"type": "legend", "cells": cells}

    @staticmethod
    def section(
        title: str,
        *figures: Data,
        code: str | None = None,
    ) -> Data:
        """Put figures under a heading.

        Args:
            title: The heading.
            *figures: The figures, from top to bottom.
            code: The lines of the solution that lead to the pictures. A section with
                pictures needs them, and no two sections have the same.

        Returns:
            The section.
        """
        return {"title": title, "code": code, "figures": list(figures)}

    @staticmethod
    def idea(*paragraphs: str) -> Data:
        """Open with the trick, in plain words for somebody new to it.

        Args:
            *paragraphs: The text, in Markdown.

        Returns:
            The section.
        """
        return Draw.section(
            "The idea",
            *(Draw.text(paragraph) for paragraph in paragraphs),
        )

    @staticmethod
    def cost(
        time: str,
        why_time: str,
        space: str,
        why_space: str,
    ) -> Data:
        """Explain the time and space complexity, for somebody new to the notation.

        Args:
            time: The time complexity, such as ``O(n)``.
            why_time: Where it comes from, and what its letters stand for.
            space: The complexity of the extra memory.
            why_space: Where it comes from.

        Returns:
            The section.
        """
        meanings = [
            f"`{name}`: {_MEANINGS[name]}"
            for name in dict.fromkeys([time, space])
            if name in _MEANINGS
        ]
        return Draw.section(
            "Time and space",
            Draw.text(
                "`O(...)` says how the work or the memory **grows** when the input "
                "grows. It is not a number of seconds, and it leaves out constant "
                "factors: twice through a list is still `O(n)`."
            ),
            Draw.text(f"**Time `{time}`:** {why_time}"),
            Draw.text(f"**Space `{space}`:** {why_space}"),
            *(
                [Draw.text("In plain words, " + "; ".join(meanings) + ".")]
                * bool(meanings)
            ),
        )

    @staticmethod
    def remember(*points: str) -> Data:
        """Close with what is worth remembering.

        Args:
            *points: One sentence each, in Markdown.

        Returns:
            The section.
        """
        return Draw.section(
            "Remember this",
            Draw.text("\n".join(f"- {point}" for point in points)),
        )


draw = Draw
