"""Find Docker from the host, where the app's runner service is out of reach."""

import json
import os
import subprocess
from pathlib import Path

import docker
from docker.errors import DockerException

SOCKET = Path("/var/run/docker.sock")


def docker_client() -> docker.DockerClient:
    """Connect to the Docker that the ``docker`` command uses.

    Docker Desktop for Mac has no ``/var/run/docker.sock``, so without
    ``DOCKER_HOST`` the SDK finds nothing; the command knows the socket.

    Returns:
        A client.

    Raises:
        DockerException: If the command's current context is broken.
    """
    if "DOCKER_HOST" in os.environ or SOCKET.exists():
        return docker.from_env()
    try:
        inspected = subprocess.run(
            ["docker", "context", "inspect"],
            capture_output=True,
            check=True,
            text=True,
        )
    except subprocess.CalledProcessError as error:
        raise DockerException(error.stderr) from error
    (context,) = json.loads(inspected.stdout)
    return docker.DockerClient(base_url=context["Endpoints"]["docker"]["Host"])
