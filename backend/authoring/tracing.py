"""Run the solution and note its variables, for an exercise's ``dry_run.py``.

Like ``drawing.py``, its source is put in front of the author's, so it uses the standard
library only. ``SOLUTION`` comes from there.
"""

import ast
import copy
import dis
import sys
from collections import deque
from collections.abc import (
    Callable,
    Iterator,
)
from functools import partial
from types import (
    FrameType,
    SimpleNamespace,
)
from typing import Any

SOLUTION = ""
# What the harness calls the code it runs.
SOLUTION_FILE = "<solution>"


def keep(value: Any) -> Any:
    """Copy lists, dictionaries and other collections, but not the objects in them.

    So the nodes of a tree stay the same objects from one note to the next.

    Args:
        value: Any value.

    Returns:
        The copy.
    """
    if isinstance(value, dict):
        copied = copy.copy(value)
        for key, item in value.items():
            copied[key] = keep(item)
        return copied
    if type(value) in (list, tuple, set, frozenset, deque):
        return type(value)(keep(item) for item in value)
    return value


def trace(
    call: Callable[[], Any],
    *at: str,
    see: Callable[[SimpleNamespace], Any] = lambda now: now,
    notes: list[Any] | None = None,
) -> tuple[Any, list[Any]]:
    """Call the solution and note its variables whenever it reaches some lines.

    Args:
        call: What to run.
        *at: The lines, without their indentation. A note is taken before the line
            runs. ``return`` stands for a function giving its result, but not for a
            ``yield`` or an exception.
        see: What to keep of each note, for objects that change later.
        notes: Where the notes go, so that they survive an exception.

    Returns:
        What the call returned, and the notes: the local variables, with the line as
        ``line``, the function as ``function``, and at its end the result as
        ``result``.

    Raises:
        ValueError: If the solution has no such line.
    """
    lines = [line.strip() for line in SOLUTION.splitlines()]
    missing = [line for line in at if line != "return" and line not in lines]
    if missing:
        raise ValueError(f"solution.py has no line {missing[0]!r}")
    notes = [] if notes is None else notes

    def watch(
        frame: FrameType,
        event: str,
        arg: Any,
    ) -> Any:
        """Take a note, if this is one of the lines.

        Args:
            frame: What is running.
            event: What happened to it.
            arg: The result, when the event is a return.

        Returns:
            This function, to go on with the frame, or None to leave it alone.
        """
        number = frame.f_lineno - 1
        if frame.f_code.co_filename != SOLUTION_FILE or number >= len(lines):
            return None
        if event == "return" and not _gives_result(frame=frame):
            return watch
        line = "return" if event == "return" else lines[number]
        if event in ("line", "return") and line in at:
            now = {name: keep(value) for name, value in frame.f_locals.items()}
            now |= {"line": line, "function": frame.f_code.co_name}
            if event == "return":
                now["result"] = keep(arg)
            sys.settrace(None)
            try:
                notes.append(see(SimpleNamespace(**now)))
            finally:
                sys.settrace(watch)
        return watch

    sys.settrace(watch)
    try:
        result = call()
    finally:
        sys.settrace(None)
    return result, notes


def _gives_result(frame: FrameType) -> bool:
    """Tell a real return from a yield or an exception, which look alike to a tracer.

    Args:
        frame: What is running.

    Returns:
        True when its last instruction was a return.
    """
    return dis.opname[frame.f_code.co_code[frame.f_lasti]].startswith("RETURN_")


def play(
    script: list[dict[str, Any]],
    answer: list[Any],
    *at: str,
    see: Callable[[SimpleNamespace], Any] = lambda now: now,
) -> Iterator[SimpleNamespace]:
    """Run the lines of a class-based sample one by one.

    Args:
        script: What ``dry_run`` was called with.
        answer: Where the values that the sample checks are added.
        *at: Lines of the solution to take notes at, as for ``trace``.
        see: What to keep of each note, as for ``trace``.

    Yields:
        After each line: the ``line``, its ``value`` (or the exception it raised), the
        ``names`` defined so far, and the ``notes``.

    Raises:
        ValueError: If a line that should raise did not.
    """
    names = dict(globals())
    for step in script:
        line = step["run"]
        is_value = isinstance(ast.parse(line).body[0], ast.Expr)
        run = eval if is_value else exec
        notes: list[Any] = []
        try:
            value, _ = trace(
                partial(run, line, names),
                *at,
                see=see,
                notes=notes,
            )
        except Exception as error:
            if not step["raises"]:
                raise
            value = error
        else:
            if step["raises"]:
                raise ValueError(f"nothing was raised at {line!r}")
        if step["check"]:
            # Later lines may change the object.
            answer.append(copy.deepcopy(value))
        yield SimpleNamespace(
            line=line,
            value=value,
            names=names,
            notes=notes,
        )
