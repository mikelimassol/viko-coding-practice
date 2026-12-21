"""Write test values and cases the way Python, and the app's pages, show them.

Keep in step with ``frontend/src/lib/format.ts``.
"""

from typing import Any

from services.models import ScriptStep


def show(value: Any) -> str:
    """Write a JSON value as Python, and a linked list or tree by its values.

    Args:
        value: The value as the harness reports it.

    Returns:
        Text such as ``[1, None]``, ``1 → 2`` or ``tree [1, None, 2]``.
    """
    if isinstance(value, list):
        return f"[{', '.join(show(value=item) for item in value)}]"
    if not isinstance(value, dict):
        return repr(value)
    # The harness sends the repr of anything that has no JSON form.
    if list(value) == ["__repr__"]:
        return str(value["__repr__"])
    if isinstance(value.get("$list"), list):
        return _linked_list(
            values=value["$list"],
            cycle_at=value.get("$cycleAt"),
        )
    if isinstance(value.get("$tree"), list):
        return f"tree {show(value=value['$tree'])}" if value["$tree"] else "None"
    items = (f"{key!r}: {show(value=item)}" for key, item in value.items())
    return f"{{{', '.join(items)}}}"


def _linked_list(
    values: list[Any],
    cycle_at: int | None,
) -> str:
    """Write a linked list by its values.

    Args:
        values: The nodes' values.
        cycle_at: The position the last node points back to, if it does.

    Returns:
        Text such as ``1 → 2 → 3``, or ``None`` for an empty list.
    """
    nodes = [show(value=value) for value in values]
    if cycle_at is not None:
        nodes.append(f"(back to node {cycle_at + 1})")
    elif len(nodes) == 1:
        # A single value on its own would look like that value, not like a list.
        nodes.append("None")
    return " → ".join(nodes) or "None"


def call_text(
    function: str,
    args: dict[str, Any],
) -> str:
    """Write a case as the call it makes.

    Args:
        function: The function's name.
        args: The arguments in signature order.

    Returns:
        Text such as ``find([1, 3], 3)``.
    """
    return f"{function}({', '.join(show(value=value) for value in args.values())})"


def step_text(step: ScriptStep) -> str:
    """Write a script step as its line of Python, with what it should give.

    Args:
        step: The step.

    Returns:
        Text such as ``lst.pop()  # expected 11``.
    """
    if step.error is not None:
        if step.error.type == "Exception":
            return f"{step.run}  # raises any exception"
        message = step.error.message
        shown = "" if message is None else f"({message!r})"
        return f"{step.run}  # raises {step.error.type}{shown}"
    if step.checks_value:
        return f"{step.run}  # expected {show(value=step.expected)}"
    return step.run
