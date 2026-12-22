"""Drawings with lines: trees, and graphs of nodes and edges.

Like ``drawing.py``, its source is put in front of the author's, so it uses the standard
library only and imports nothing from this package.
"""

from collections.abc import (
    Callable,
    Hashable,
    Iterable,
    Mapping,
    Sequence,
)
from math import (
    cos,
    pi,
    sin,
)
from typing import Any

Data = dict[str, Any]
Place = tuple[float, float]


def draw_tree(
    label: str,
    root: Any,
    box: Callable[[Any], Data],
) -> Data:
    """Draw a binary tree from its nodes. ``draw.tree`` takes a list of boxes instead.

    Args:
        label: What the tree shows.
        root: The top node, with ``left`` and ``right``, or None.
        box: Draws the box of a node.

    Returns:
        The figure.
    """
    boxes: list[Data | None] = []
    waiting = [root]
    # The list grows as it is read, so the nodes come level by level.
    for node in waiting:
        boxes.append(None if node is None else box(node))
        if node is not None:
            waiting += [node.left, node.right]
    while boxes and boxes[-1] is None:
        boxes.pop()
    return {"type": "tree", "label": label, "nodes": boxes}


def draw_edge(
    start: Hashable,
    end: Hashable,
    label: object = "",
    tone: str = "plain",
    arrow: bool = False,
) -> Data:
    """Draw a line between two nodes of a graph.

    Args:
        start: The name of the first node.
        end: The name of the second node.
        label: A word on the line, such as its cost.
        tone: Its colour, as for a box.
        arrow: Whether it points to the second node.

    Returns:
        The edge, for ``draw_graph``.
    """
    return {
        "start": start,
        "end": end,
        "label": str(label),
        "tone": tone,
        "arrow": arrow,
    }


def draw_graph(
    label: str,
    nodes: Mapping[Any, Data],
    edges: Iterable[Data],
    places: Mapping[Any, Place] | None = None,
) -> Data:
    """Draw nodes with lines between them.

    Args:
        label: What the graph shows.
        nodes: The box of each node, by name.
        edges: The lines, from ``draw_edge``.
        places: Where each node goes, as (column, row), counted in boxes from
            the top left. Without it, they stand in a circle.

    Returns:
        The figure.
    """
    places = _circle(names=list(nodes)) if places is None else places
    numbers = {name: number for number, name in enumerate(nodes)}
    return {
        "type": "graph",
        "label": label,
        "nodes": [
            {**box, "x": places[name][0], "y": places[name][1]}
            for name, box in nodes.items()
        ],
        "edges": [
            {
                **edge,
                "start": numbers[edge["start"]],
                "end": numbers[edge["end"]],
            }
            for edge in edges
        ],
    }


def draw_branches(
    label: str,
    root: Any,
    children: Callable[[Any], Iterable[Any]],
    box: Callable[[Any], Data],
) -> Data:
    """Draw a tree whose nodes can have any number of children.

    Args:
        label: What the tree shows.
        root: The top item.
        children: Lists the items below an item, from left to right.
        box: Draws the box of an item.

    Returns:
        The figure, which is a graph.
    """
    boxes: dict[int, Data] = {}
    places: dict[int, Place] = {}
    edges: list[Data] = []
    column = 0.0

    def add(
        item: Any,
        level: int,
    ) -> int:
        """Place an item above the middle of its children.

        Args:
            item: The item.
            level: How far down it is.

        Returns:
            Its number in the drawing.
        """
        nonlocal column
        number = len(boxes)
        boxes[number] = box(item)
        below = [add(item=child, level=level + 1) for child in children(item)]
        if below:
            middle = (places[below[0]][0] + places[below[-1]][0]) / 2
        else:
            middle = column
            column += 1
        places[number] = (middle, float(level))
        edges.extend(draw_edge(start=number, end=child) for child in below)
        return number

    add(item=root, level=0)
    return draw_graph(
        label=label,
        nodes=boxes,
        edges=edges,
        places=places,
    )


def draw_choices(
    label: str,
    steps: Iterable[tuple[Sequence[object], Data]],
    root: object = "start",
) -> Data:
    """Draw the choices of a search as a tree: each way down is one try.

    Args:
        label: What the tree shows.
        steps: Each choice in the order it was made: the choices before it, and its
            box, whose text is the choice. A crossed-out one has nothing below it.
        root: The word at the top.

    Returns:
        The figure.
    """
    # The same fields as in ``Draw.cell``, which this file can't import.
    boxes: list[Data] = [
        {"text": str(root), "tone": "plain", "strike": False, "note": ""}
    ]
    children: list[list[int]] = [[]]
    # The latest box of each way. The same choices can be made twice.
    latest: dict[tuple[str, ...], int] = {(): 0}
    for before, box in steps:
        way = tuple(str(choice) for choice in before)
        children[latest[way]].append(len(boxes))
        if not box["strike"]:
            latest[(*way, box["text"])] = len(boxes)
        boxes.append(box)
        children.append([])
    return draw_branches(
        label=label,
        root=0,
        children=children.__getitem__,
        box=boxes.__getitem__,
    )


def _circle(names: list[Any]) -> dict[Any, Place]:
    """Place nodes evenly on a circle, starting at the top left.

    Args:
        names: The nodes, in the order of the clock.

    Returns:
        The place of each node.
    """
    size = max(1.0, len(names) / 3.5)
    places = {}
    for number, name in enumerate(names):
        turn = 2 * pi * number / len(names) - 3 * pi / 4
        # A box is wider than it is high, so the circle is drawn a little higher.
        places[name] = (
            round(size * (1 + cos(turn)), ndigits=2),
            round(size * 1.1 * (1 + sin(turn)), ndigits=2),
        )
    return places
