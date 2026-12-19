"""Sandbox harness: run user code against cases, answering one request at a time.

Started by ``supervisor.py`` as ``python -I -S``, with the standard library only.
Each request is a JSON line on stdin: first the code, then one case at a time. Each
answer is a JSON line on fd 3, which ``main`` points at the supervisor's pipe, so
user output (fds 1 and 2) is captured separately and never mistaken for an answer.
"""

import io
import json
import math
import os
import signal
import sys
import time
import traceback
from collections.abc import (
    Callable,
    Iterator,
    Sequence,
)
from contextlib import contextmanager
from functools import partial
from types import (
    FrameType,
    ModuleType,
)
from typing import Any

SOLUTION_FILE = "<solution>"
SOLUTION_MODULE = "solution"
STEP_FILE = "<test>"
SUPPORT_FILE = "<support>"
OUTPUT_LIMIT = 4096
TRACEBACK_LIMIT = 4096
MAX_DEPTH = 100
MAX_INT_BITS = 10_000  # json.dumps refuses ints past 4300 digits (about 14,000 bits)
RESULT_FD = 3


class _CaseTimeout(BaseException):  # noqa: N818
    """Raised by the timer.

    A BaseException, so user code's ``except Exception`` can't eat it.
    """


_timer_fired = False


def _on_alarm(
    signum: int,
    frame: FrameType | None,
) -> None:
    """Handle the per-case timer: record the expiry, then raise.

    Args:
        signum: Ignored; only SIGALRM is handled.
        frame: Ignored.

    Raises:
        _CaseTimeout: Always.
    """
    global _timer_fired
    _timer_fired = True
    raise _CaseTimeout


def _clean(text: str) -> str:
    """Escape lone surrogates, which no UTF-8 JSON reader accepts.

    ``str.encode`` is called on the class, so a str subclass can't override it.

    Args:
        text: Text from the user's code.

    Returns:
        The text, with everything but lone surrogates unchanged.
    """
    return str.encode(text, "utf-8", "backslashreplace").decode("utf-8")


def _repr_value(value: object) -> dict[str, str]:
    """Return the ``__repr__`` fallback form for a value.

    Args:
        value: A value with no JSON form.

    Returns:
        ``{"__repr__": ...}``, trimmed, with a placeholder when ``repr`` fails.

    Raises:
        _CaseTimeout: If the timer fires inside the user's ``__repr__``.
    """
    try:
        text = repr(value)
    except BaseException as exc:  # noqa: BLE001
        if isinstance(exc, _CaseTimeout):
            raise
        text = f"<unrepresentable {type(value).__name__}>"
    return {"__repr__": _clean(text[:OUTPUT_LIMIT])}


def serialise(
    value: object,
    support: Sequence[ModuleType] = (),
) -> object:
    """Turn a returned value into plain JSON data.

    Args:
        value: Whatever the user's function returned.
        support: The exercise's support modules.

    Returns:
        JSON-safe data: lists for tuples, sorted lists for sets, ``$list`` and
        ``$tree`` dicts for support nodes, ``__class__`` dicts for the user's own
        class instances, and ``{"__repr__": ...}`` for everything else (including
        cycles, non-finite floats and deep nesting).
    """
    return _serialise(
        value=value,
        support=support,
        depth=0,
        path=set(),
    )


def _serialise(
    *,
    value: object,
    support: Sequence[ModuleType],
    depth: int,
    path: set[int],
) -> object:
    """Serialise one value, recursing into containers.

    Args:
        value: The value.
        support: The exercise's support modules.
        depth: How deeply it is nested.
        path: Ids of the containers being visited, to stop at cycles.

    Returns:
        JSON-safe data, as ``serialise`` describes.
    """
    if isinstance(value, int) and not isinstance(value, bool):
        return value if value.bit_length() <= MAX_INT_BITS else _repr_value(value=value)
    if isinstance(value, str):
        return _clean(text=value)
    if value is None or isinstance(value, bool):
        return value
    if isinstance(value, float):
        return value if math.isfinite(value) else _repr_value(value=value)
    if depth >= MAX_DEPTH or id(value) in path:
        return _repr_value(value=value)
    path.add(id(value))
    try:
        if isinstance(value, list | tuple):
            return [
                _serialise(
                    value=item,
                    support=support,
                    depth=depth + 1,
                    path=path,
                )
                for item in value
            ]
        if isinstance(value, set | frozenset):
            try:
                ordered = sorted(value)
            except TypeError:
                ordered = sorted(
                    value,
                    key=repr,
                )
            return [
                _serialise(
                    value=item,
                    support=support,
                    depth=depth + 1,
                    path=path,
                )
                for item in ordered
            ]
        if isinstance(value, dict):
            # A dict that only looks like a list or tree must not pass for one.
            if all(isinstance(key, str) for key in value) and not any(
                module.MARKER in value for module in support
            ):
                return {
                    _clean(text=key): _serialise(
                        value=item,
                        support=support,
                        depth=depth + 1,
                        path=path,
                    )
                    for key, item in value.items()
                }
            return _repr_value(value=value)
        for module in support:
            if isinstance(value, module.NODE):
                return {
                    key: _serialise(
                        value=item,
                        support=support,
                        depth=depth + 1,
                        path=path,
                    )
                    for key, item in module.dump(value).items()
                }
        if type(value).__module__ == SOLUTION_MODULE:
            attributes = getattr(value, "__dict__", {})
            result: dict[str, object] = {"__class__": _clean(text=type(value).__name__)}
            for name, item in attributes.items():
                if isinstance(name, str) and not name.startswith("_"):
                    result[_clean(text=name)] = _serialise(
                        value=item,
                        support=support,
                        depth=depth + 1,
                        path=path,
                    )
            return result
        return _repr_value(value=value)
    finally:
        path.discard(id(value))


def _build_nodes(
    value: object,
    support: Sequence[ModuleType],
) -> object:
    """Replace each ``$list`` and ``$tree`` in an argument with its nodes.

    Args:
        value: The argument, or a part of it.
        support: The exercise's support modules.

    Returns:
        The value with real nodes.
    """
    if isinstance(value, dict):
        for module in support:
            if module.MARKER in value:
                nodes: object = module.build(value)
                return nodes
        return {
            key: _build_nodes(
                value=item,
                support=support,
            )
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [
            _build_nodes(
                value=item,
                support=support,
            )
            for item in value
        ]
    return value


def resolve_args(
    args: dict[str, object],
    namespace: dict[str, object],
    support: Sequence[ModuleType] = (),
) -> list[object]:
    """Return the argument values in listed order, as the function takes them.

    ``{"$ref": NAME}`` becomes the named object, and support values become nodes.

    Args:
        args: The case's arguments, in signature order (names are ignored).
        namespace: The user's namespace, for ``$ref`` lookups.
        support: The exercise's support modules.

    Returns:
        The positional arguments.
    """
    resolved: list[object] = []
    for value in args.values():
        if isinstance(value, dict) and set(value) == {"$ref"}:
            resolved.append(namespace[str(value["$ref"])])
        elif support:
            resolved.append(
                _build_nodes(
                    value=value,
                    support=support,
                )
            )
        else:
            resolved.append(value)
    return resolved


def _error_info(exc: BaseException) -> dict[str, object]:
    """Describe an exception raised by the user's code.

    Args:
        exc: The exception.

    Returns:
        Its type and message, with the last line and the traceback frames that are
        in the solution.
    """
    frames = [
        frame
        for frame in traceback.extract_tb(exc.__traceback__)
        if frame.filename == SOLUTION_FILE
    ]
    try:
        message = str(exc.args[0]) if exc.args else ""
    except BaseException:  # noqa: BLE001
        message = ""
    return {
        "type": _clean(text=type(exc).__name__),
        "message": _clean(text=message),
        "line": frames[-1].lineno if frames else None,
        "traceback": _clean(
            text="".join(traceback.format_list(frames))[:TRACEBACK_LIMIT]
        ),
    }


def _read_capture(path: str) -> str:
    """Read the first 4 KB of a capture file.

    Args:
        path: The capture file.

    Returns:
        The text, with invalid UTF-8 replaced.
    """
    with open(path, "rb") as handle:
        return handle.read(OUTPUT_LIMIT).decode(
            "utf-8",
            errors="replace",
        )


@contextmanager
def _captured_output(path: str) -> Iterator[None]:
    """Send fds 1 and 2, ``sys.stdout`` and ``sys.stderr`` to a file, then restore them.

    The file is truncated first, so one case's output never eats the next case's
    budget. The container's fsize ulimit is 1 MB; main() ignores SIGXFSZ so a write
    past it raises OSError in the user's code instead of killing us.

    Args:
        path: The capture file, created if needed.

    Yields:
        Control while output goes to the file.
    """
    capture_fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    saved_out, saved_err = os.dup(1), os.dup(2)
    old_stdout, old_stderr = sys.stdout, sys.stderr
    try:
        os.dup2(capture_fd, 1)
        os.dup2(capture_fd, 2)
        sys.stdout = _text_stream(descriptor=1)
        sys.stderr = _text_stream(descriptor=2)
        yield
    finally:
        for stream in (sys.__stdout__, sys.__stderr__):
            try:
                if stream is not None:
                    stream.flush()
            except (OSError, ValueError):
                pass
        sys.stdout, sys.stderr = old_stdout, old_stderr
        os.dup2(saved_out, 1)
        os.dup2(saved_err, 2)
        for descriptor in (saved_out, saved_err, capture_fd):
            os.close(descriptor)


def _text_stream(descriptor: int) -> io.TextIOWrapper:
    """Open an unbuffered text stream on a descriptor, without owning it.

    Args:
        descriptor: The open file descriptor.

    Returns:
        The stream. Closing it leaves the descriptor open.
    """
    return io.TextIOWrapper(
        io.FileIO(
            descriptor,
            mode="w",
            closefd=False,
        ),
        encoding="utf-8",
        errors="replace",
        write_through=True,
    )


def _run_one(
    *,
    call: Callable[[], object],
    time_limit_s: float,
    capture_path: str,
) -> dict[str, object]:
    """Run one case with its output captured and the timer armed.

    Args:
        call: Runs the user's code and returns its value as JSON data.
        time_limit_s: Seconds before the timer fires.
        capture_path: The capture file, removed afterwards.

    Returns:
        The case's result, ready to send.
    """
    global _timer_fired
    _timer_fired = False
    process = os.getpid()
    status = "ok"
    value: object = None
    error: dict[str, object] | None = None
    try:
        with _captured_output(path=capture_path):
            signal.setitimer(signal.ITIMER_REAL, time_limit_s)
            try:
                value = call()
            except _CaseTimeout:
                status = "timeout"
            except BaseException as exc:  # noqa: BLE001
                status = "error"
                error = _error_info(exc=exc)
            finally:
                signal.setitimer(signal.ITIMER_REAL, 0)
    except _CaseTimeout:
        # The timer fired while an error was being described.
        status = "timeout"
    if os.getpid() != process:
        # A child that the user's code forked; only the original answers.
        os._exit(0)
    if _timer_fired:
        # User code can swallow the timer's exception (a bare except); the flag
        # still records that the limit was hit.
        status, value, error = "timeout", None, None
    result: dict[str, object] = {
        "status": status,
        "stdout": _read_capture(path=capture_path),
        "error": error,
    }
    if status == "ok":
        result["value"] = value
    os.unlink(capture_path)
    return result


def _load_support(
    name: str,
    source: str,
) -> ModuleType:
    """Execute one of our own support modules.

    Args:
        name: The module's name.
        source: Its source.

    Returns:
        The module, with its ``MARKER``, ``NODE``, ``build`` and ``dump``.
    """
    module = ModuleType(name)
    exec(
        compile(
            source=source,
            filename=SUPPORT_FILE,
            mode="exec",
        ),
        module.__dict__,
    )
    return module


def _load_solution(
    code: str,
    namespace: dict[str, object],
    support: Sequence[ModuleType],
) -> None:
    """Execute the user's module-level code.

    A user who defines a node class of their own, such as the one in the starter's
    comment, gets nodes of that class.

    Args:
        code: The user's source.
        namespace: The solution module's namespace, filled in place.
        support: The exercise's support modules.
    """
    for module in support:
        namespace[module.NODE.__name__] = module.NODE
    exec(
        compile(
            source=code,
            filename=SOLUTION_FILE,
            mode="exec",
        ),
        namespace,
    )
    for module in support:
        own = namespace.get(module.NODE.__name__)
        if isinstance(own, type):
            module.__dict__["NODE"] = own


def _call_case(
    case: dict[str, Any],
    namespace: dict[str, object],
    support: Sequence[ModuleType],
) -> object:
    """Call the function a case names, with the case's arguments.

    Args:
        case: ``{"function", "args"}``.
        namespace: The solution module's namespace.
        support: The exercise's support modules.

    Returns:
        What the function returned, as JSON data.

    Raises:
        NameError: If the user's code does not define the function.
    """
    name = case["function"]
    if name not in namespace:
        raise NameError(f"name '{name}' is not defined")
    function: Any = namespace[name]
    return serialise(
        value=function(
            *resolve_args(
                args=case["args"],
                namespace=namespace,
                support=support,
            )
        ),
        support=support,
    )


def _run_step(
    step: dict[str, Any],
    namespace: dict[str, object],
    support: Sequence[ModuleType],
) -> object:
    """Run one line of a script.

    Args:
        step: ``{"run", "value"}``: a line of Python written by the exercise's author,
            and whether its value is needed.
        namespace: The script's names, updated in place.
        support: The exercise's support modules.

    Returns:
        The value as JSON data, or None when it is not needed.
    """
    code = compile(
        source=step["run"],
        filename=STEP_FILE,
        mode="eval" if step["value"] else "exec",
    )
    if step["value"]:
        return serialise(
            value=eval(code, namespace),
            support=support,
        )
    exec(code, namespace)
    return None


def _run_script(
    script: list[dict[str, Any]],
    namespace: dict[str, object],
    support: Sequence[ModuleType],
    steps: list[dict[str, object]],
) -> None:
    """Run a script's lines in order, carrying on after one that raises.

    Args:
        script: The lines, as ``_run_step`` takes them.
        namespace: The solution module's namespace, which is left unchanged.
        support: The exercise's support modules.
        steps: Filled with each line's result, so a timeout keeps the earlier ones.

    Raises:
        _CaseTimeout: If the case's timer fires.
    """
    names = dict(namespace)
    # One limit for the whole script, because the results of a run are capped.
    traceback_left = TRACEBACK_LIMIT
    for line in script:
        step: dict[str, object] = {"status": "ok", "value": None, "error": None}
        try:
            step["value"] = _run_step(
                step=line,
                namespace=names,
                support=support,
            )
        except _CaseTimeout:
            raise
        except BaseException as exc:  # noqa: BLE001
            error = _error_info(exc=exc)
            error["traceback"] = str(error["traceback"])[:traceback_left]
            traceback_left -= len(str(error["traceback"]))
            step["status"] = "error"
            step["error"] = error
        steps.append(step)


class Session:
    """The user's loaded code and the settings its cases run with."""

    def __init__(self, capture_dir: str) -> None:
        """Register an empty solution module and the case timer.

        Args:
            capture_dir: Writable directory for the output capture file.
        """
        self._capture_path = os.path.join(capture_dir, "capture.out")
        self._time_limit_s = 0.0
        self._support: list[ModuleType] = []
        # A real, registered module: dataclasses look their class's module up in
        # sys.modules to resolve string annotations.
        module = ModuleType(SOLUTION_MODULE)
        self._namespace = module.__dict__
        self._previous_module = sys.modules.get(SOLUTION_MODULE)
        sys.modules[SOLUTION_MODULE] = module
        self._previous_handler = signal.signal(signal.SIGALRM, _on_alarm)

    def handle(self, request: dict[str, Any]) -> dict[str, object]:
        """Load the code or run one case.

        Args:
            request: ``{"code", "support", "timeLimitMs"}`` first, then
                ``{"function", "args"}`` or ``{"script"}`` for each case.

        Returns:
            The result: the status, output and error, with the value of a call or
            the steps of a script.
        """
        steps: list[dict[str, object]] = []
        if "code" in request:
            self._time_limit_s = request["timeLimitMs"] / 1000
            self._support = [
                _load_support(
                    name=name,
                    source=source,
                )
                for name, source in request["support"].items()
            ]
            call = partial(
                _load_solution,
                code=request["code"],
                namespace=self._namespace,
                support=self._support,
            )
        elif "script" in request:
            call = partial(
                _run_script,
                script=request["script"],
                namespace=self._namespace,
                support=self._support,
                steps=steps,
            )
        else:
            call = partial(
                _call_case,
                case=request,
                namespace=self._namespace,
                support=self._support,
            )
        result = _run_one(
            call=call,
            time_limit_s=self._time_limit_s,
            capture_path=self._capture_path,
        )
        if "script" in request:
            result.pop("value", None)
            result["steps"] = steps
        return result

    def close(self) -> None:
        """Put the previous module and signal handler back."""
        signal.signal(signal.SIGALRM, self._previous_handler)
        if self._previous_module is None:
            sys.modules.pop(SOLUTION_MODULE, None)
        else:
            sys.modules[SOLUTION_MODULE] = self._previous_module


def _write_answer(answer: dict[str, object]) -> None:
    """Write one answer as a JSON line to the supervisor's pipe (fd 3).

    Args:
        answer: The result, with the request's id.
    """
    data = (json.dumps(answer) + "\n").encode("utf-8")
    while data:
        data = data[os.write(RESULT_FD, data) :]


def main() -> None:
    """Answer each request on stdin until it closes."""
    # Lowest priority, so a fork bomb can't keep the supervisor waiting.
    os.nice(19)
    os.dup2(1, RESULT_FD)
    requests = os.fdopen(os.dup(0), "rb")
    # From here fds 0, 1 and 2 go nowhere between cases: the user's code can't read
    # a request with input(), and late writes (a thread, a buffered sys.__stdout__)
    # can't reach the supervisor.
    devnull = os.open(os.devnull, os.O_RDWR)
    for descriptor in (0, 1, 2):
        os.dup2(devnull, descriptor)
    os.close(devnull)
    # Ignore SIGXFSZ: past the 1 MB fsize ulimit a write must raise OSError in
    # the user's code (an ordinary error result), not kill the harness.
    signal.signal(signal.SIGXFSZ, signal.SIG_IGN)
    os.environ.clear()
    session = Session(capture_dir="/tmp")
    for line in requests:
        request = json.loads(line)
        _write_answer({**session.handle(request=request), "id": request["id"]})


if __name__ == "__main__":
    main()
