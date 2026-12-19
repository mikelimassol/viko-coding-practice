"""Supervisor: feed the harness one case at a time and report what it answers.

The container's first process, run as ``python -I -S`` with the standard library
only. The payload arrives as JSON on stdin and one JSON line per result goes to
stdout. The user's code runs in a second process (``harness.py``), which sees only
the case it is working on and can't open, signal or read this one.
"""

import ctypes
import json
import os
import secrets
import select
import signal
import subprocess
import sys
import threading
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

HARNESS = Path(__file__).with_name("harness.py")
OUTPUT_LIMIT = 4096
# The app reads this much and no more, so nothing past it is worth sending.
MAX_OUTPUT_BYTES = 512 * 1024
# The harness stops its own code at the limit and keeps what it printed. This is how
# much longer it may take before it is stopped from here instead.
GRACE_SECONDS = 0.5
POLL_SECONDS = 0.05
# Longer than any run the app allows: a container whose app has died ends itself.
MAX_LIFETIME_SECONDS = 40
PR_SET_DUMPABLE = 4

Ask = Callable[[dict[str, Any]], dict[str, Any] | None]


class BadReplyError(Exception):
    """The harness's pipe carried something other than the answer to the request."""


class Worker:
    """The harness process, asked one thing at a time."""

    def __init__(self, time_limit_s: float) -> None:
        """Start the process.

        Args:
            time_limit_s: Seconds the harness allows each request.
        """
        self._allowed = time_limit_s + GRACE_SECONDS
        self._process = subprocess.Popen(
            [sys.executable, "-I", "-S", str(HARNESS)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            env={},
        )
        assert self._process.stdin is not None
        os.set_blocking(self._process.stdin.fileno(), False)

    def ask(self, request: dict[str, Any]) -> dict[str, Any] | None:
        """Send one request and wait for its answer.

        Each request has its own random id, so an answer can't be written before
        the question is known.

        Args:
            request: The code to load, or a case to run.

        Returns:
            The answer, a timeout when none comes in time, or None when the process
            has ended.

        Raises:
            BadReplyError: If the answer is not one, or not to this request.
        """
        request_id = secrets.token_hex(8)
        started = time.monotonic()
        try:
            self._send(
                data=json.dumps({**request, "id": request_id}).encode() + b"\n",
                deadline=started + self._allowed,
            )
            # The time limit is for the case, not for sending it.
            started = time.monotonic()
            line = self._read_line(deadline=started + self._allowed)
        except BrokenPipeError:
            return None
        except TimeoutError:
            return {
                "status": "timeout",
                "stdout": "",
                "error": None,
                "durationMs": _milliseconds_since(started),
            }
        if line is None:
            return None
        try:
            reply = json.loads(line)
        except (ValueError, RecursionError) as error:
            raise BadReplyError from error
        if not isinstance(reply, dict) or reply.pop("id", None) != request_id:
            raise BadReplyError
        # Measured here, because the user's code can change the harness's clock.
        reply["durationMs"] = _milliseconds_since(started)
        return reply

    def _send(
        self,
        data: bytes,
        deadline: float,
    ) -> None:
        """Write a request, which the harness may be too busy to read.

        Args:
            data: The request line.
            deadline: When to give up, on the monotonic clock.

        Raises:
            TimeoutError: If the deadline passes first.
            BrokenPipeError: If the process has ended.
        """
        assert self._process.stdin is not None
        pipe = self._process.stdin.fileno()
        while data:
            left = max(deadline - time.monotonic(), 0)
            if not select.select([], [pipe], [], left)[1]:
                raise TimeoutError
            data = data[os.write(pipe, data) :]

    def _read_line(self, deadline: float) -> bytes | None:
        """Read exactly one line from the harness.

        Args:
            deadline: When to give up, on the monotonic clock.

        Returns:
            The line, or None when the process ended without one.

        Raises:
            TimeoutError: If the deadline passes first.
            BadReplyError: If the line is too long or something follows it.
        """
        assert self._process.stdout is not None
        pipe = self._process.stdout.fileno()
        data = b""
        while (left := deadline - time.monotonic()) > 0:
            # Short waits, because a forked child can hold the pipe open after the
            # harness itself has gone. Look at the process first: what it wrote
            # before it ended is then already in the pipe.
            ended = self._process.poll() is not None
            if not select.select([pipe], [], [], min(left, POLL_SECONDS))[0]:
                if ended:
                    return None
                continue
            chunk = os.read(pipe, 65536)
            if not chunk:
                return None
            data += chunk
            if len(data) > MAX_OUTPUT_BYTES:
                raise BadReplyError
            line, newline, rest = data.partition(b"\n")
            if rest:
                raise BadReplyError
            if newline:
                return line
        raise TimeoutError

    def stop(self) -> None:
        """Kill the process. Any it started end with the container."""
        self._process.kill()
        self._process.wait()


def _milliseconds_since(started: float) -> int:
    """Return the whole milliseconds since a time on the monotonic clock.

    Args:
        started: The earlier time.

    Returns:
        The milliseconds.
    """
    return round((time.monotonic() - started) * 1000)


def _result(
    index: int,
    reply: dict[str, Any],
) -> dict[str, Any]:
    """Build a case's result from the fields a reply may set.

    Args:
        index: The case's index.
        reply: The harness's answer.

    Returns:
        The result.
    """
    fields = ("status", "value", "steps", "stdout", "error", "durationMs")
    return {
        "index": index,
        **{field: reply[field] for field in fields if field in reply},
    }


def supervise(
    payload: dict[str, Any],
    ask: Ask,
    emit: Callable[[dict[str, Any]], None],
) -> None:
    """Load the user's code, then run each case, emitting one result per case.

    If the code fails to load, the first case reports it with ``loadFailed`` and
    nothing else runs. Otherwise whatever it printed while loading is added to the
    start of the first case's output. Nothing runs after a timeout or after the
    harness has gone.

    Args:
        payload: ``{"code", "timeLimitMs", "support", "cases"}``.
        ask: Sends the harness one request and returns its answer, or None.
        emit: Called with each result.
    """
    cases: list[dict[str, Any]] = payload["cases"]
    if not cases:
        return
    loaded = ask({key: payload[key] for key in ("code", "support", "timeLimitMs")})
    if loaded is None:
        return
    if loaded.get("status") != "ok":
        first = _result(
            index=cases[0]["index"],
            reply=loaded,
        )
        emit({**first, "loadFailed": True})
        return
    load_output = str(loaded.get("stdout"))
    for case in cases:
        reply = ask({field: case[field] for field in case if field != "index"})
        if reply is None:
            return
        output = f"{load_output}{reply.get('stdout')}".encode(errors="replace")
        # A character split by the cut is dropped.
        reply["stdout"] = output[:OUTPUT_LIMIT].decode(errors="ignore")
        load_output = ""
        emit(
            _result(
                index=case["index"],
                reply=reply,
            )
        )
        if reply.get("status") == "timeout":
            return


class Output:
    """Writes results to stdout, up to what the app reads."""

    def __init__(self) -> None:
        """Start with nothing written."""
        self._written = 0

    def emit(self, result: dict[str, Any]) -> None:
        """Write one result as a JSON line.

        Args:
            result: The case's result.

        Raises:
            BadReplyError: If it isn't valid JSON data, or the results are too long.
        """
        try:
            line = json.dumps(
                result,
                allow_nan=False,
                ensure_ascii=False,
            ).encode()
        except (ValueError, RecursionError) as error:
            raise BadReplyError from error
        self._written += len(line) + 1
        if self._written > MAX_OUTPUT_BYTES:
            raise BadReplyError
        sys.stdout.buffer.write(line + b"\n")
        sys.stdout.buffer.flush()


def protect() -> None:
    """Keep the user's code, which has the same user id, away from this process.

    The kernel then refuses to open its files and memory. It also drops every signal
    that the container's first process has no handler for, so this one has none.

    Raises:
        OSError: If the kernel refuses.
    """
    if ctypes.CDLL(None, use_errno=True).prctl(PR_SET_DUMPABLE, 0, 0, 0, 0) != 0:
        raise OSError(ctypes.get_errno(), "Could not protect the supervisor")
    signal.signal(signal.SIGINT, signal.SIG_DFL)


def limit_lifetime() -> None:
    """End this process, and so the container, after ``MAX_LIFETIME_SECONDS``."""
    timer = threading.Timer(
        interval=MAX_LIFETIME_SECONDS,
        function=os._exit,
        args=[1],
    )
    timer.daemon = True
    timer.start()


def main() -> None:
    """Read the payload from stdin and stream the results to stdout."""
    protect()
    limit_lifetime()
    payload = json.loads(sys.stdin.buffer.read())
    worker = Worker(time_limit_s=payload["timeLimitMs"] / 1000)
    try:
        supervise(
            payload=payload,
            ask=worker.ask,
            emit=Output().emit,
        )
    except BadReplyError:
        # Not a result line, so the app reports the whole run as a runner error.
        print("malformed", flush=True)
    finally:
        worker.stop()


if __name__ == "__main__":
    main()
