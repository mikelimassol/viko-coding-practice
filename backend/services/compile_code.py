"""Compile the code on stdin in this process, and print the syntax error, if any.

``services/syntax.py`` runs this file as ``python -I -S``. A few hundred bytes of
source can take gigabytes to compile, so the limits apply to this process only.
"""

import json
import resource
import sys

MEMORY_BYTES = 256 * 1024 * 1024
CPU_SECONDS = 5


def main() -> None:
    """Print ``{"error": null}``, or the error's message, line and column."""
    resource.setrlimit(resource.RLIMIT_CPU, (CPU_SECONDS, CPU_SECONDS))
    # macOS, where only the tests run, refuses this limit.
    if sys.platform == "linux":
        resource.setrlimit(resource.RLIMIT_AS, (MEMORY_BYTES, MEMORY_BYTES))
    error: dict[str, object] | None = None
    try:
        compile(
            source=sys.stdin.buffer.read().decode(encoding="utf-8"),
            filename="<solution>",
            mode="exec",
        )
    except SyntaxError as problem:
        error = {
            "message": problem.msg,
            "line": problem.lineno,
            "column": problem.offset,
        }
    except MemoryError, RecursionError:
        error = {
            "message": "Source too complex to parse",
            "line": None,
            "column": None,
        }
    except ValueError as problem:
        error = {
            "message": str(problem),
            "line": None,
            "column": None,
        }
    print(json.dumps({"error": error}))


if __name__ == "__main__":
    main()
