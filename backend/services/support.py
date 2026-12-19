"""The shared list and tree types: which there are, and whether a value uses them well.

Their code is in ``exercises/_support/`` and runs only in the sandbox.
"""

from collections.abc import Iterable
from pathlib import Path
from typing import Any

from exceptions import CatalogError
from services.models import SupportName

SUPPORT_FOLDER = "_support"
NODE_NAMES: dict[SupportName, str] = {
    "linked_list": "ListNode",
    "tree": "TreeNode",
}
_MARKERS: dict[str, SupportName] = {
    "$list": "linked_list",
    "$tree": "tree",
}
_CYCLE = "$cycleAt"


def read_support(
    root: Path,
    names: Iterable[SupportName],
) -> dict[str, str]:
    """Read the source of support modules.

    Args:
        root: The exercises directory.
        names: The modules.

    Returns:
        Each module's source by its name.

    Raises:
        CatalogError: If a file cannot be read.
    """
    sources: dict[str, str] = {}
    for name in names:
        path = root / SUPPORT_FOLDER / f"{name}.py"
        try:
            sources[name] = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            raise CatalogError(f"{path}: cannot read: {error}") from error
    return sources


def check_value(
    value: Any,
    support: Iterable[SupportName],
) -> None:
    """Check every ``$list`` and ``$tree`` inside a case's value.

    Args:
        value: An argument or an expected value.
        support: The support modules the exercise loads.

    Raises:
        ValueError: If one is malformed, or its module is not loaded.
    """
    if isinstance(value, list):
        for item in value:
            check_value(
                value=item,
                support=support,
            )
    elif isinstance(value, dict):
        marker = next((key for key in _MARKERS if key in value), None)
        if marker is not None:
            _check_nodes(
                data=value,
                marker=marker,
                support=support,
            )
            return
        for item in value.values():
            check_value(
                value=item,
                support=support,
            )


def check_expected(
    value: Any,
    support: Iterable[SupportName],
) -> None:
    """Check an expected value, where an empty list or tree is written as null.

    Args:
        value: The expected value.
        support: The support modules the exercise loads.

    Raises:
        ValueError: If ``check_value`` rejects it, or it is an empty list or tree,
            which no result ever equals.
    """
    check_value(
        value=value,
        support=support,
    )
    items = value if isinstance(value, list) else [value]
    for item in items:
        if isinstance(item, dict) and any(item.get(key) == [] for key in _MARKERS):
            raise ValueError("an empty list or tree is expected as null")


def _check_nodes(
    data: dict[str, Any],
    marker: str,
    support: Iterable[SupportName],
) -> None:
    """Check one list or tree.

    Args:
        data: Its JSON form.
        marker: The key that holds its values.
        support: The support modules the exercise loads.

    Raises:
        ValueError: If it is malformed, or its module is not loaded.
    """
    if _MARKERS[marker] not in support:
        raise ValueError(f"{marker} needs {_MARKERS[marker]!r} in support")
    values = data[marker]
    allowed = {marker, _CYCLE} if marker == "$list" else {marker}
    if not isinstance(values, list) or not data.keys() <= allowed:
        raise ValueError(f"{marker} takes a list of values, and {sorted(allowed)} only")
    if any(isinstance(item, list | dict) for item in values):
        raise ValueError(f"{marker} holds plain values only")
    if marker == "$tree":
        _check_levels(values=values)
    elif _CYCLE in data and (
        type(data[_CYCLE]) is not int or data[_CYCLE] not in range(len(values))
    ):
        raise ValueError(f"{_CYCLE} is not a position in the list")


def _check_levels(values: list[Any]) -> None:
    """Check that a tree's values are in level order, with no null at the end.

    Args:
        values: The values, with null for a missing child.

    Raises:
        ValueError: If a value has no parent, or the last one is null.
    """
    if values and values[-1] is None:
        raise ValueError("$tree ends with null")
    places = 1
    for value in values:
        if places == 0:
            raise ValueError("$tree has a value without a parent")
        places += -1 if value is None else 1
