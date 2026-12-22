"""The drawings with lines: binary trees, graphs and trees with many children."""

from types import SimpleNamespace

from authoring.diagrams import (
    draw_branches,
    draw_choices,
    draw_edge,
    draw_graph,
    draw_tree,
)
from authoring.drawing import draw
from services.models import DryRunGraph


def test_a_tree_lists_its_boxes_level_by_level() -> None:
    low = SimpleNamespace(val=3, left=None, right=None)
    top = SimpleNamespace(val=1, left=None, right=low)
    figure = draw_tree(
        label="Tree",
        root=top,
        box=lambda node: draw.cell(text=node.val),
    )
    texts = [box and box["text"] for box in figure["nodes"]]
    assert texts == ["1", None, "3"]
    assert draw_tree(label="Tree", root=None, box=draw.cell)["nodes"] == []


def test_a_graph_names_its_nodes_by_position() -> None:
    figure = draw_graph(
        label="Map",
        nodes={"a": draw.cell(text="A"), "b": draw.cell(text="B")},
        edges=[draw_edge(start="b", end="a", label=7, arrow=True)],
        places={"a": (0, 0), "b": (2, 1)},
    )
    graph = DryRunGraph.model_validate(obj=figure)
    assert [(node.text, node.x, node.y) for node in graph.nodes] == [
        ("A", 0, 0),
        ("B", 2, 1),
    ]
    assert (graph.edges[0].start, graph.edges[0].end) == (1, 0)
    assert graph.edges[0].label == "7"


def test_nodes_without_places_stand_apart_in_a_circle() -> None:
    figure = draw_graph(
        label="Map",
        nodes={name: draw.cell(text=name) for name in range(8)},
        edges=[],
    )
    places = [(node["x"], node["y"]) for node in figure["nodes"]]
    assert min(min(place) for place in places) >= 0
    assert all(
        abs(x - other_x) >= 1 or abs(y - other_y) >= 0.6
        for number, (x, y) in enumerate(places)
        for other_x, other_y in places[:number]
    )


def test_a_branch_stands_above_the_middle_of_its_children() -> None:
    below = {"top": ["a", "b"], "a": ["c", "d"]}
    figure = draw_branches(
        label="Tree",
        root="top",
        children=lambda item: below.get(item, []),
        box=draw.cell,
    )
    places = {node["text"]: (node["x"], node["y"]) for node in figure["nodes"]}
    assert places == {
        "top": (1.25, 0),
        "a": (0.5, 1),
        "c": (0, 2),
        "d": (1, 2),
        "b": (2, 1),
    }
    assert len(figure["edges"]) == 4


def test_choices_hang_below_the_latest_way_they_belong_to() -> None:
    figure = draw_choices(
        label="Tries",
        steps=[
            ([], draw.cell(text=1)),
            ([1], draw.cell(text=2, strike=True)),
            ([1], draw.cell(text=2)),
            ([1, 2], draw.cell(text=3)),
        ],
    )
    assert [node["text"] for node in figure["nodes"]] == ["start", "1", "2", "2", "3"]
    pairs = {(edge["start"], edge["end"]) for edge in figure["edges"]}
    assert pairs == {(0, 1), (1, 2), (1, 3), (3, 4)}
