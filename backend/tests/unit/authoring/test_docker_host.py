"""Finding Docker from the host."""

from pathlib import Path

import pytest

from authoring.docker_host import docker_client
from runner_service.docker_sandbox import (
    UNREACHABLE_REASON,
    DockerSandbox,
)


def test_a_broken_docker_context_reads_as_docker_unreachable(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    command = tmp_path / "docker"
    command.write_text(data="#!/bin/sh\necho 'no such context' >&2\nexit 1\n")
    command.chmod(mode=0o755)
    monkeypatch.setenv(
        name="PATH",
        value=str(tmp_path),
    )
    monkeypatch.delenv(
        name="DOCKER_HOST",
        raising=False,
    )
    monkeypatch.setattr(
        "authoring.docker_host.SOCKET",
        tmp_path / "docker.sock",
    )
    status = DockerSandbox(
        client_factory=docker_client,
        owner="tests",
    ).status()
    assert (status.available, status.reason) == (False, UNREACHABLE_REASON)
