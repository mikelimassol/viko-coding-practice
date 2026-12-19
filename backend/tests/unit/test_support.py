"""The shared list and tree types: building, dumping and checking them."""

from pathlib import Path
from typing import Any

import pytest

from exceptions import CatalogError
from main import EXERCISES_DIR
from services.catalog import load_catalog
from services.models import SupportName
from services.support import (
    NODE_NAMES,
    check_expected,
    check_value,
    read_support,
)
from tests.harness import (
    case,
    ok,
    run,
    script,
)
from tests.helpers import write_exercise

BOTH: list[SupportName] = ["linked_list", "tree"]
SOURCES = read_support(
    root=EXERCISES_DIR,
    names=BOTH,
)


def call(
    tmp_path: Path,
    code: str,
    *values: Any,
) -> dict[str, Any]:
    """Call ``f`` with the values, with both support modules loaded."""
    (result,) = run(
        code=code,
        cases=[case(0, "f", {str(n): value for n, value in enumerate(values)})],
        tmp_path=tmp_path,
        support=SOURCES,
    )
    return result


@pytest.mark.parametrize(
    "value",
    [
        {"$list": [1, 2, 2]},
        {"$list": [3, 0, 1, 2], "$cycleAt": 1},
        {"$list": [1], "$cycleAt": 0},
        {"$list": list(range(20_000))},
        {"$tree": [1, None, 2]},
        {"$tree": [1, 2, 3, None, 4, None, 5, 6]},
        [{"$list": [1]}, {"$tree": [2]}, 3],
        {"$tree": [0, False, ""]},
    ],
)
def test_nodes_survive_the_round_trip(
    tmp_path: Path,
    value: Any,
) -> None:
    check_value(
        value=value,
        support=BOTH,
    )
    result = call(tmp_path, "def f(x): return x", value)
    assert result["value"] == value


@pytest.mark.parametrize("value", [{"$list": []}, {"$tree": []}])
def test_an_empty_list_or_tree_is_none(
    tmp_path: Path,
    value: Any,
) -> None:
    assert call(tmp_path, "def f(x): return x is None", value)["value"] is True


def test_nodes_are_linked_as_written(tmp_path: Path) -> None:
    code = """
def f(head, root):
    assert head.next.next.next is head.next
    return [head.val, root.left, root.right.val, root.right.left.val]
"""
    result = call(
        tmp_path,
        code,
        {"$list": [1, 2, 3], "$cycleAt": 1},
        {"$tree": [1, None, 2, 3]},
    )
    assert result["value"] == [1, None, 2, 3]


def test_the_users_own_copy_of_the_class_works_too(tmp_path: Path) -> None:
    code = """
class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next

    def __lt__(self, other):
        return self.val < other.val

def f(head):
    assert isinstance(head, ListNode) and head < head.next
    return ListNode(0, head)
"""
    assert call(tmp_path, code, {"$list": [1, 2]})["value"] == {"$list": [0, 1, 2]}


@pytest.mark.parametrize("value", [{"$list": [1]}, {"$tree": [1]}])
def test_a_dict_that_looks_like_nodes_is_not_one(
    tmp_path: Path,
    value: Any,
) -> None:
    result = call(tmp_path, f"def f(): return {value}")
    assert result["value"] == {"__repr__": str(value)}


def test_a_subclass_of_a_node_is_dumped_as_a_node(tmp_path: Path) -> None:
    code = "class Mine(ListNode): pass\ndef f(): return Mine(1, Mine(2))"
    assert call(tmp_path, code)["value"] == {"$list": [1, 2]}


@pytest.mark.parametrize(
    ("body", "text"),
    [
        ("root = TreeNode(1); root.left = root; return root", "appears twice"),
        ("leaf = TreeNode(2); return TreeNode(1, leaf, leaf)", "appears twice"),
    ],
)
def test_a_graph_is_not_a_tree(
    tmp_path: Path,
    body: str,
    text: str,
) -> None:
    result = call(tmp_path, f"def f(): {body}")
    assert text in result["value"]["__repr__"]


def test_a_none_value_is_not_a_missing_child(tmp_path: Path) -> None:
    result = call(tmp_path, "def f(): return TreeNode(1, TreeNode(None))")
    assert result["value"] == {"$tree": [1, {"__repr__": "None"}]}


def test_a_node_linked_to_something_else_is_an_error(tmp_path: Path) -> None:
    result = call(tmp_path, "def f(): return ListNode(1, 5)")
    assert result["error"]["message"] == "'int' object has no attribute 'next'"


def test_scripts_can_use_the_classes(tmp_path: Path) -> None:
    results = run(
        code="def length(head): return 1 + length(head.next) if head else 0",
        cases=[script(0, "a = ListNode(1, ListNode(2))", "=length(a)", "=a.next")],
        tmp_path=tmp_path,
        support=SOURCES,
    )
    assert results[0]["steps"] == [ok(None), ok(2), ok({"$list": [2]})]


def test_without_support_there_are_no_classes(tmp_path: Path) -> None:
    (result,) = run(
        code="def f(x): return [x, 'ListNode' in globals()]",
        cases=[case(0, "f", {"x": {"$list": [1]}})],
        tmp_path=tmp_path,
    )
    assert result["value"] == [{"$list": [1]}, False]


def test_each_module_defines_the_class_the_catalog_names() -> None:
    for name, source in SOURCES.items():
        scope: dict[str, Any] = {}
        exec(source, scope)
        assert scope["NODE"].__name__ == NODE_NAMES[name]  # type: ignore[index]


@pytest.mark.parametrize(
    ("value", "message"),
    [
        ({"$list": 1}, "takes a list"),
        ({"$list": [1], "extra": 1}, "takes a list"),
        ({"$tree": [1], "$cycleAt": 0}, "takes a list"),
        ({"$list": [1], "$cycleAt": 1}, "not a position"),
        ({"$list": [], "$cycleAt": 0}, "not a position"),
        ({"$list": [1], "$cycleAt": 0.0}, "not a position"),
        ({"$list": [1], "$cycleAt": False}, "not a position"),
        ({"$list": [{"$list": [1]}]}, "plain values only"),
        ({"$tree": [1, None]}, "ends with null"),
        ({"$tree": [None, 1]}, "without a parent"),
        ({"$tree": [1, None, None, 2]}, "without a parent"),
        ([{"a": {"$tree": [None]}}], "ends with null"),
    ],
)
def test_rejects_a_malformed_value(
    value: Any,
    message: str,
) -> None:
    with pytest.raises(
        ValueError,
        match=message,
    ):
        check_value(
            value=value,
            support=BOTH,
        )


@pytest.mark.parametrize("value", [{"$list": []}, [{"$tree": []}]])
def test_an_empty_list_is_expected_as_null(value: Any) -> None:
    with pytest.raises(
        ValueError,
        match="expected as null",
    ):
        check_expected(
            value=value,
            support=BOTH,
        )


LIST_CASE = {"args": {"value": {"$list": [1]}}, "expected": {"$list": [1]}}


def _with_support(root: Path) -> None:
    folder = root / "_support"
    folder.mkdir()
    for name, source in SOURCES.items():
        (folder / f"{name}.py").write_text(data=source)


def test_the_catalog_loads_the_modules_an_exercise_lists(tmp_path: Path) -> None:
    _with_support(root=tmp_path)
    steps = [{"run": "n = ListNode(1)"}, {"run": "n", "expected": {"$list": [1]}}]
    write_exercise(
        root=tmp_path,
        support=["linked_list"],
        samples=[LIST_CASE, {"script": steps}],
    )
    exercise = load_catalog(root=tmp_path).get(slug="echo")
    assert exercise.support == {"linked_list": SOURCES["linked_list"]}


@pytest.mark.parametrize(
    ("bad", "message"),
    [
        (LIST_CASE, "case 1: \\$list needs 'linked_list' in support"),
        ({"args": {"value": 1}, "expected": {"$tree": [1]}}, "\\$tree needs 'tree'"),
        ({"script": [{"run": "ListNode(1)"}]}, "unknown names \\['ListNode'\\]"),
    ],
)
def test_the_catalog_rejects_nodes_without_their_module(
    tmp_path: Path,
    bad: dict[str, Any],
    message: str,
) -> None:
    write_exercise(
        root=tmp_path,
        samples=[{"args": {"value": 1}, "expected": 1}, bad],
    )
    with pytest.raises(
        CatalogError,
        match=message,
    ):
        load_catalog(root=tmp_path)


def test_a_missing_module_stops_the_catalog(tmp_path: Path) -> None:
    write_exercise(
        root=tmp_path,
        support=["tree"],
    )
    with pytest.raises(
        CatalogError,
        match="tree.py: cannot read",
    ):
        load_catalog(root=tmp_path)
