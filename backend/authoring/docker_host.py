"""Find Docker from the host, where the app's docker-proxy is out of reach."""

import json
import os
import subprocess
from pathlib import Path

import docker


def docker_client() -> docker.DockerClient:
    """Connect to the Docker that the ``docker`` command uses.

    Docker Desktop for Mac has no ``/var/run/docker.sock``, so without
    ``DOCKER_HOST`` the SDK finds nothing; the command knows the socket.

    Returns:
        A client.
    """
    if "DOCKER_HOST" in os.environ or Path("/var/run/docker.sock").exists():
        return docker.from_env()
    inspected = subprocess.run(
        ["docker", "context", "inspect"],
        capture_output=True,
        check=True,
        text=True,
    )
    (context,) = json.loads(inspected.stdout)
    return docker.DockerClient(base_url=context["Endpoints"]["docker"]["Host"])
