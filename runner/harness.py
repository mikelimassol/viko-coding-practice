"""Sandbox harness: runs user code against cases and reports one JSON result per case.

Runs as ``python -I -S`` inside the locked-down runner container, with the
standard library only. The payload arrives as JSON on stdin; each result is one
JSON line on fd 3, which ``main`` points at the container's real stdout so user
output (fds 1 and 2) can be captured separately and can never forge a result.
"""

import io
import json
import math
import os
import signal
import sys
import time
import traceback
from collections.abc import Callable
from types import FrameType, ModuleType
from typing import Any

SOLUTION_FILE = "<solution>"
SOLUTION_MODULE = "solution"
OUTPUT_LIMIT = 4096
TRACEBACK_LIMIT = 4096
MAX_DEPTH = 100
MAX_INT_BITS = 10_000  # json.dumps refuses ints past 4300 digits (about 14,000 bits)
RESULT_FD = 3


class _CaseTimeout(BaseException):  # noqa: N818
    """Raised by the timer; a BaseException so user code's ``except Exception`` can't eat it."""


_timer_fired = False


def _on_alarm(signum: int, frame: FrameType | None) -> None:
    """Signal handler for the per-case timer: records the expiry, then raises."""
    global _timer_fired
    _timer_fired = True
    raise _CaseTimeout


def _clean(text: str) -> str:
    """Escape lone surrogates, which no UTF-8 JSON reader accepts; other text is unchanged.

    ``str.encode`` is called on the class, so a str subclass can't override it.
    """
    return str.encode(text, "utf-8", "backslashreplace").decode("utf-8")


def _repr_value(value: object) -> dict[str, str]:
    """Return the ``__repr__`` fallback form for a value."""
    try:
        text = repr(value)
    except BaseException as exc:  # noqa: BLE001
        if isinstance(exc, _CaseTimeout):
            raise
        text = f"<unrepresentable {type(value).__name__}>"
    return {"__repr__": _clean(text[:OUTPUT_LIMIT])}


def serialise(value: object) -> object:
    """Turn a returned value into plain JSON data.

    Args:
        value: Whatever the user's function returned.

    Returns:
        JSON-safe data: lists for tuples, sorted lists for sets, ``__class__``
        dicts for the user's own class instances, and ``{"__repr__": ...}`` for
        everything else (including cycles, non-finite floats and deep nesting).
    """
    return _serialise(value=value, depth=0, path=set())


def _serialise(*, value: object, depth: int, path: set[int]) -> object:
    """Recursive worker for ``serialise``; ``path`` holds the ids being visited."""
    if isinstance(value, int) and not isinstance(value, bool):
        return value if value.bit_length() <= MAX_INT_BITS else _repr_value(value)
    if isinstance(value, str):
        return _clean(value)
    if value is None or isinstance(value, bool):
        return value
    if isinstance(value, float):
        return value if math.isfinite(value) else _repr_value(value)
    if depth >= MAX_DEPTH or id(value) in path:
        return _repr_value(value)
    path.add(id(value))
    try:
        if isinstance(value, list | tuple):
            return [_serialise(value=item, depth=depth + 1, path=path) for item in value]
        if isinstance(value, set | frozenset):
            try:
                ordered = sorted(value)
            except TypeError:
                ordered = sorted(value, key=repr)
            return [_serialise(value=item, depth=depth + 1, path=path) for item in ordered]
        if isinstance(value, dict):
            if all(isinstance(key, str) for key in value):
                return {
                    _clean(key): _serialise(value=item, depth=depth + 1, path=path)
                    for key, item in value.items()
                }
            return _repr_value(value)
        if type(value).__module__ == SOLUTION_MODULE:
            attributes = getattr(value, "__dict__", {})
            result: dict[str, object] = {"__class__": _clean(type(value).__name__)}
            for name, item in attributes.items():
                if isinstance(name, str) and not name.startswith("_"):
                    result[_clean(name)] = _serialise(value=item, depth=depth + 1, path=path)
            return result
        return _repr_value(value)
    finally:
        path.discard(id(value))


def resolve_args(args: dict[str, object], namespace: dict[str, object]) -> list[object]:
    """Return the argument values in listed order, resolving ``{"$ref": NAME}``.

    Args:
        args: The case's arguments, in signature order (names are ignored).
        namespace: The user's namespace, for ``$ref`` lookups.

    Returns:
        The positional arguments.
    """
    resolved: list[object] = []
    for value in args.values():
        if isinstance(value, dict) and set(value) == {"$ref"}:
            resolved.append(namespace[str(value["$ref"])])
        else:
            resolved.append(value)
    return resolved


def _error_info(exc: BaseException) -> dict[str, object]:
    """Describe an exception: type, message, last solution line and solution frames."""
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
        "type": _clean(type(exc).__name__),
        "message": _clean(message),
        "line": frames[-1].lineno if frames else None,
        "traceback": _clean("".join(traceback.format_list(frames))[:TRACEBACK_LIMIT]),
    }


def _read_capture(path: str) -> str:
    """Return the first 4 KB of a capture file, decoded leniently."""
    with open(path, "rb") as handle:
        return handle.read(OUTPUT_LIMIT).decode("utf-8", errors="replace")


def _run_one(
    *,
    call: Callable[[], object],
    index: int,
    time_limit_s: float,
    capture_path: str,
) -> dict[str, object]:
    """Run one case with fds 1 and 2 captured and the timer armed."""
    # A fresh file per case (O_TRUNC), so one case's output never eats the next
    # case's budget. The container's fsize ulimit is 1 MB; main() ignores SIGXFSZ
    # so a write past it raises OSError in the user's code instead of killing us.
    capture_fd = os.open(capture_path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    saved_out, saved_err = os.dup(1), os.dup(2)
    old_stdout, old_stderr = sys.stdout, sys.stderr
    global _timer_fired
    _timer_fired = False
    status = "ok"
    value: object = None
    error: dict[str, object] | None = None
    started = time.perf_counter()
    try:
        os.dup2(capture_fd, 1)
        os.dup2(capture_fd, 2)
        sys.stdout = io.TextIOWrapper(
            io.FileIO(1, "w", closefd=False),
            encoding="utf-8",
            errors="replace",
            write_through=True,
        )
        sys.stderr = io.TextIOWrapper(
            io.FileIO(2, "w", closefd=False),
            encoding="utf-8",
            errors="replace",
            write_through=True,
        )
        signal.setitimer(signal.ITIMER_REAL, time_limit_s)
        try:
            value = serialise(call())
        except _CaseTimeout:
            status = "timeout"
        except BaseException as exc:  # noqa: BLE001
            status = "error"
            error = _error_info(exc)
        finally:
            signal.setitimer(signal.ITIMER_REAL, 0)
    except _CaseTimeout:
        status = "timeout"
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
    if _timer_fired:
        # User code can swallow the timer's exception (a bare except); the flag
        # still records that the limit was hit.
        status, value, error = "timeout", None, None
    duration_ms = round((time.perf_counter() - started) * 1000)
    result: dict[str, object] = {
        "index": index,
        "status": status,
        "stdout": _read_capture(capture_path),
        "error": error,
        "durationMs": duration_ms,
    }
    if status == "ok":
        result["value"] = value
    os.unlink(capture_path)
    return result


def run_cases(
    payload: dict[str, Any],
    emit: Callable[[dict[str, object]], None],
    capture_dir: str,
) -> None:
    """Execute the user's code once, then each case, emitting one result per case.

    Args:
        payload: ``{"code", "timeLimitMs", "support", "cases"}``.
        emit: Called with each result dict.
        capture_dir: Writable directory for the per-case output capture files.
    """
    cases: list[dict[str, Any]] = payload["cases"]
    time_limit_s = payload["timeLimitMs"] / 1000
    # A real, registered module: dataclasses look their class's module up in
    # sys.modules to resolve string annotations.
    module = ModuleType(SOLUTION_MODULE)
    namespace = module.__dict__
    previous_module = sys.modules.get(SOLUTION_MODULE)
    sys.modules[SOLUTION_MODULE] = module
    previous = signal.signal(signal.SIGALRM, _on_alarm)
    try:
        if not cases:
            return
        capture_path = os.path.join(capture_dir, "capture.out")

        def load() -> object:
            exec(compile(payload["code"], SOLUTION_FILE, "exec"), namespace)
            return None

        loaded = _run_one(
            call=load,
            index=cases[0]["index"],
            time_limit_s=time_limit_s,
            capture_path=capture_path,
        )
        if loaded["status"] != "ok":
            emit(loaded)
            return
        for item in cases:

            def call(item: dict[str, Any] = item) -> object:
                function = namespace.get(item["function"])
                if function is None and item["function"] not in namespace:
                    raise NameError(f"name '{item['function']}' is not defined")
                return function(*resolve_args(item["args"], namespace))  # type: ignore[operator]

            result = _run_one(
                call=call,
                index=item["index"],
                time_limit_s=time_limit_s,
                capture_path=capture_path,
            )
            emit(result)
            if result["status"] == "timeout":
                return
    finally:
        signal.signal(signal.SIGALRM, previous)
        if previous_module is None:
            sys.modules.pop(SOLUTION_MODULE, None)
        else:
            sys.modules[SOLUTION_MODULE] = previous_module


def _write_result(result: dict[str, object]) -> None:
    """Write one result as a JSON line to the saved stdout (fd 3)."""
    data = (json.dumps(result) + "\n").encode("utf-8")
    while data:
        data = data[os.write(RESULT_FD, data) :]


def main() -> None:
    """Read the payload from stdin and stream results to fd 3."""
    payload = json.loads(sys.stdin.read())
    os.dup2(1, RESULT_FD)
    # From here fds 1 and 2 go nowhere between cases, so stray or late writes
    # (a thread, a buffered sys.__stdout__) can't reach the container's stdout.
    devnull = os.open(os.devnull, os.O_WRONLY)
    os.dup2(devnull, 1)
    os.dup2(devnull, 2)
    os.close(devnull)
    # Ignore SIGXFSZ: past the 1 MB fsize ulimit a write must raise OSError in
    # the user's code (an ordinary error result), not kill the harness.
    signal.signal(signal.SIGXFSZ, signal.SIG_IGN)
    os.environ.clear()
    run_cases(payload, _write_result, "/tmp")


if __name__ == "__main__":
    main()
