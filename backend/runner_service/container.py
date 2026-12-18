"""The runner container's image, labels and settings. Nothing else chooses them."""

from typing import Any

from docker.api.client import APIClient
from docker.types import (
    LogConfig,
    Ulimit,
)

RUNNER_IMAGE = "coding-practice-runner:latest"
OWNER_LABEL = "coding-practice.owner"

# Settings that docker-py takes on the container; every other setting in
# container_options() belongs to the host config.
_CONTAINER_KEYS = frozenset(
    {
        "user",
        "environment",
        "labels",
        "stdin_open",
        "tty",
    }
)


def container_options(owner: str) -> dict[str, Any]:
    """List every runner container setting, in one place.

    Args:
        owner: Who starts the container, so that a cleanup removes only its own.

    Returns:
        docker-py keyword arguments: the keys in ``_CONTAINER_KEYS`` go to
        ``create_container``, the rest to ``create_host_config``. There are no
        mounts, and the environment is empty.
    """
    return {
        "network_mode": "none",
        "user": "10001:10001",
        "cap_drop": ["ALL"],
        "security_opt": ["no-new-privileges"],
        "privileged": False,
        "read_only": True,
        "tmpfs": {"/tmp": "size=16m,noexec,nosuid"},
        "mem_limit": "256m",
        "memswap_limit": "256m",
        "nano_cpus": 1_000_000_000,
        "pids_limit": 64,
        "ulimits": [
            Ulimit(
                name="nofile",
                soft=64,
                hard=64,
            ),
            Ulimit(
                name="fsize",
                soft=1_048_576,
                hard=1_048_576,
            ),
        ],
        # Room for every result the app reads, escaped; the rest is dropped.
        "log_config": LogConfig(
            type=LogConfig.types.JSON,
            config={
                "max-size": "4m",
                "max-file": "1",
            },
        ),
        "environment": {},
        "labels": {OWNER_LABEL: owner},
        "stdin_open": True,
        "tty": False,
    }


def create_arguments(
    api: APIClient,
    owner: str,
) -> dict[str, Any]:
    """Build the arguments of docker-py's ``create_container``.

    Args:
        api: The low-level client, which builds the host config.
        owner: Who starts the container.

    Returns:
        The image and every setting, the host's under ``host_config``.
    """
    options = container_options(owner=owner)
    host = {key: options[key] for key in options if key not in _CONTAINER_KEYS}
    return {
        "image": RUNNER_IMAGE,
        "host_config": api.create_host_config(**host),
        **{key: options[key] for key in _CONTAINER_KEYS},
    }
