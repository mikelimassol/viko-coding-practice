"""Check that code compiles, in a short-lived process with its own limits."""

import json
import subprocess
import sys
from pathlib import Path

from services.models import SyntaxErrorInfo

COMPILE_SCRIPT = Path(__file__).with_name("compile_code.py")
TIMEOUT_SECONDS = 10

_TOO_COMPLEX = SyntaxErrorInfo(
    message="Source too complex to parse",
    line=None,
    column=None,
)


def check_syntax(code: str) -> SyntaxErrorInfo | None:
    """Compile the code without running it.

    Compiling also finds what parsing misses, such as ``return`` outside a function.

    Args:
        code: The user's code.

    Returns:
        The error's details, or None when the code compiles. Code that needs too much
        memory or time to compile is an error too.

    Raises:
        subprocess.CalledProcessError: If the check itself is broken.
    """
    try:
        done = subprocess.run(
            [sys.executable, "-I", "-S", "-W", "ignore", str(COMPILE_SCRIPT)],
            input=code.encode(encoding="utf-8"),
            capture_output=True,
            timeout=TIMEOUT_SECONDS,
            env={},
        )
    except subprocess.TimeoutExpired:
        return _TOO_COMPLEX
    if done.returncode < 0:
        # Killed at its CPU limit, or crashed by running out of memory.
        return _TOO_COMPLEX
    done.check_returncode()
    error = json.loads(done.stdout)["error"]
    return None if error is None else SyntaxErrorInfo.model_validate(obj=error)
