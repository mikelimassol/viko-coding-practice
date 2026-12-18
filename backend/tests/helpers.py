"""Values and builders shared by the backend tests."""

import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

from fastapi.testclient import TestClient

from exceptions import RunnerUnavailableError
from services.models import (
    Account,
    Exercise,
    HarnessResult,
    JudgeOutcome,
    Kind,
    RunnerStatus,
    SandboxOutput,
)

REPO_ROOT = Path(__file__).resolve().parents[2]

# Runs code through the real sandbox and judges it; the ``judge_code`` fixture.
JudgeCode = Callable[[Exercise, Kind, str], JudgeOutcome]

# Nothing listens on port 1, so any query fails at once instead of needing PostgreSQL.
UNUSED_DATABASE_URL = "postgresql+psycopg://unused:unused@127.0.0.1:1/unused"

ACCOUNT = Account(
    id=1,
    email="ada@example.com",
)

EMAIL = ACCOUNT.email

PASSWORD = "correct horse battery"


class FakeClock:
    """A clock that tests move by hand.

    Attributes:
        now: The time it reads, in seconds.
    """

    def __init__(self) -> None:
        """Start at an arbitrary time."""
        self.now = 1000.0

    def __call__(self) -> float:
        """Read the clock.

        Returns:
            The current fake time.
        """
        return self.now


def sign_up(
    client: TestClient,
    email: str = EMAIL,
) -> dict[str, Any]:
    """Create an account through the API, leaving the client signed in.

    Args:
        client: The client, which keeps the session cookie.
        email: The account's email.

    Returns:
        The account the API returned.
    """
    response = client.post(
        url="/api/auth/sign-up",
        json={"email": email, "password": PASSWORD},
    )
    assert response.status_code == 201, response.text
    account: dict[str, Any] = response.json()
    return account


def sign_in(
    client: TestClient,
    email: str = EMAIL,
    password: str = PASSWORD,
) -> int:
    """Try to sign in through the API.

    Args:
        client: The client, which keeps the session cookie on success.
        email: The email to try.
        password: The password to try.

    Returns:
        The response status.
    """
    return client.post(
        url="/api/auth/sign-in",
        json={"email": email, "password": password},
    ).status_code


HIDDEN_SENTINEL = "hidden-sentinel-7f3a"

SOURCE = {
    "name": "Exercism",
    "url": "https://example.com",
    "license": "MIT",
    "originalSource": None,
    "originalSourceUrl": None,
}


def write_exercise(
    root: Path,
    slug: str = "echo",
    **overrides: Any,
) -> Path:
    """Write a valid minimal exercise: ``echo(value)`` returns ``value``.

    Args:
        root: The exercises directory.
        slug: The exercise's slug and folder name.
        **overrides: ``samples``, ``hidden``, ``starter`` and ``solution`` replace
            whole files (the case lists are dumped as JSON). Any other key
            replaces or adds an ``exercise.json`` key, as given.

    Returns:
        The exercise folder.
    """
    folder = root / slug
    folder.mkdir(parents=True)
    meta: dict[str, Any] = {
        "slug": slug,
        "title": "Echo",
        "difficulty": "easy",
        "topics": ["strings"],
        "entrypoint": "echo",
        "exports": ["echo"],
        "constraints": [],
        "examples": [{"input": "echo(1)", "output": "1", "explanation": None}],
        "compare": "exact",
        "timeLimitMs": 1000,
        "order": 1,
        "source": SOURCE,
    }
    files: dict[str, Any] = {
        "samples": [
            {"args": {"value": 1}, "expected": 1},
            {"args": {"value": "a"}, "expected": "a"},
        ],
        "hidden": [
            {"args": {"value": 2}, "expected": 2},
            {"args": {"value": HIDDEN_SENTINEL}, "expected": HIDDEN_SENTINEL},
            {"args": {"value": [3]}, "expected": [3]},
        ],
        "starter": "def echo(value):\n    pass\n",
        "solution": "def echo(value):\n    return value\n",
    }
    for key, value in overrides.items():
        if key in files:
            files[key] = value
        else:
            meta[key] = value
    (folder / "exercise.json").write_text(data=json.dumps(meta))
    (folder / "prompt.md").write_text(data="Return the value.\n")
    (folder / "starter.py").write_text(data=files["starter"])
    (folder / "solution.py").write_text(data=files["solution"])
    for name in ("samples", "hidden"):
        (folder / f"{name}.json").write_text(data=json.dumps(files[name]))
    return folder


class FakeSandbox:
    """A sandbox that returns scripted outputs instead of starting containers.

    Attributes:
        available: What ``status`` reports.
        runs: How many payloads ``run`` has received.
        on_run: Called with each payload before it returns, for tests that look at
            the world while the sandbox is busy.
    """

    def __init__(
        self,
        outputs: list[SandboxOutput] | None = None,
        available: bool = True,
        error: RunnerUnavailableError | None = None,
        on_run: Callable[[], None] | None = None,
    ) -> None:
        """Script the sandbox.

        Args:
            outputs: Returned by ``run``, one per call, in order.
            available: What ``status`` reports.
            error: Raised by ``run`` instead of returning.
            on_run: Called at the start of each ``run``.
        """
        self.outputs = list(outputs or [])
        self.available = available
        self.error = error
        self.on_run = on_run
        self.runs = 0

    def status(self) -> RunnerStatus:
        """Report the scripted availability.

        Returns:
            The status.
        """
        if self.available:
            return RunnerStatus(
                available=True,
                reason=None,
            )
        return RunnerStatus(
            available=False,
            reason="Docker is not reachable",
        )

    def run(
        self,
        payload: dict[str, Any],
        wall_clock: float,
    ) -> SandboxOutput:
        """Return the next scripted output.

        Args:
            payload: Ignored.
            wall_clock: Ignored.

        Returns:
            The next output.

        Raises:
            RunnerUnavailableError: If one was scripted.
        """
        self.runs += 1
        if self.on_run is not None:
            self.on_run()
        if self.error is not None:
            raise self.error
        return self.outputs.pop(0)


def ok_result(
    index: int,
    value: Any,
    stdout: str = "",
) -> HarnessResult:
    """Build a harness result for a case that returned a value.

    Args:
        index: The case's index.
        value: What the function returned.
        stdout: What it printed.

    Returns:
        The result.
    """
    return HarnessResult(
        index=index,
        status="ok",
        value=value,
        stdout=stdout,
        duration_ms=1,
    )
