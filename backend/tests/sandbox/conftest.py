"""Run sandbox tests against the real runner image in Docker."""

from collections.abc import Iterator
from pathlib import Path
from uuid import uuid4

import pytest

from authoring.docker_host import docker_client
from runner_service.container import (
    OWNER_LABEL,
    RUNNER_IMAGE,
)
from runner_service.docker_sandbox import DockerSandbox
from services.judge import judge
from services.models import (
    Exercise,
    JudgeOutcome,
    Kind,
)
from services.sandbox import (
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


@pytest.fixture(scope="session")
def runner_image() -> None:
    """Build the runner image once per session, so tests run the current harness."""
    docker_client().images.build(
        path=str(REPO_ROOT / "runner"),
        tag=RUNNER_IMAGE,
        rm=True,
    )


@pytest.fixture
def sandbox(runner_image: None) -> Iterator[DockerSandbox]:
    """A sandbox on the real Docker; no runner container may outlive the test."""
    # Its own owner, so the app and other test runs on this Docker don't matter.
    owner = f"pytest-{uuid4().hex}"
    yield DockerSandbox(
        client_factory=docker_client,
        owner=owner,
    )
    leftover = docker_client().containers.list(
        all=True,
        filters={"label": f"{OWNER_LABEL}={owner}"},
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
