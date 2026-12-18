"""Run sandbox tests against the real runner image in Docker."""

import json
import os
import subprocess
from collections.abc import Iterator
from pathlib import Path

import docker
import pytest

from services.judge import judge
from services.models import (
    Exercise,
    JudgeOutcome,
    Kind,
)
from services.sandbox import (
    RUNNER_IMAGE,
    RUNNER_LABEL,
    DockerSandbox,
    build_payload,
    wall_clock_seconds,
)
from tests.helpers import (
    REPO_ROOT,
    JudgeCode,
)


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    """Mark every test in this directory as a sandbox test.

    Args:
        items: Collected tests, updated in place.
    """
    for item in items:
        if item.path.is_relative_to(Path(__file__).parent):
            item.add_marker(marker=pytest.mark.sandbox)


@pytest.fixture(
    scope="session",
    autouse=True,
)
def docker_host() -> Iterator[None]:
    """Point ``docker.from_env`` at the current Docker context's socket.

    Docker Desktop for Mac has no ``/var/run/docker.sock``, so without
    ``DOCKER_HOST`` the SDK finds nothing; the ``docker`` CLI knows the socket.
    """
    if "DOCKER_HOST" in os.environ or Path("/var/run/docker.sock").exists():
        yield
        return
    inspected = subprocess.run(
        ["docker", "context", "inspect"],
        capture_output=True,
        check=True,
        text=True,
    )
    (context,) = json.loads(inspected.stdout)
    with pytest.MonkeyPatch.context() as patch:
        patch.setenv(
            name="DOCKER_HOST",
            value=context["Endpoints"]["docker"]["Host"],
        )
        yield


@pytest.fixture(scope="session")
def runner_image(docker_host: None) -> None:
    """Build the runner image once per session, so tests run the current harness."""
    docker.from_env().images.build(
        path=str(REPO_ROOT / "runner"),
        tag=RUNNER_IMAGE,
        rm=True,
    )


@pytest.fixture
def sandbox(runner_image: None) -> Iterator[DockerSandbox]:
    """A sandbox on the real Docker; no runner container may outlive the test."""
    yield DockerSandbox(client_factory=docker.from_env)
    leftover = docker.from_env().containers.list(
        all=True,
        filters={"label": RUNNER_LABEL},
    )
    assert leftover == []


@pytest.fixture
def judge_code(sandbox: DockerSandbox) -> JudgeCode:
    """Run code through the real sandbox and judge it, as Run and Submit will."""

    def run(
        exercise: Exercise,
        kind: Kind,
        code: str,
    ) -> JudgeOutcome:
        """Run and judge one piece of code.

        Args:
            exercise: The exercise.
            kind: ``run`` or ``submit``.
            code: The code.

        Returns:
            The judge's outcome.
        """
        output = sandbox.run(
            payload=build_payload(
                exercise=exercise,
                kind=kind,
                code=code,
            ),
            wall_clock=wall_clock_seconds(
                exercise=exercise,
                kind=kind,
            ),
        )
        return judge(
            exercise=exercise,
            kind=kind,
            output=output,
        )

    return run
