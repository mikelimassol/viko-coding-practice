"""Run untrusted code in a fresh, locked-down runner container (PLAN.md §5).

This module is the only place that talks to Docker and the only place that holds
the container settings. Each Run or Submit gets its own container: the payload
goes in on stdin, one JSON result per case comes back on the container's stdout,
and the container is always removed.
"""

import json
import logging
import socket
import threading
import time
from collections.abc import Callable
from http import HTTPStatus
from typing import (
    Any,
    Literal,
    Protocol,
)

import requests
import urllib3
from docker import DockerClient
from docker.errors import (
    APIError,
    DockerException,
    ImageNotFound,
)
from docker.types import Ulimit
from pydantic import ValidationError

from exceptions import RunnerUnavailableError
from services.models import (
    Exercise,
    HarnessResult,
    Kind,
    RunnerStatus,
    SandboxOutput,
)

logger = logging.getLogger(__name__)

RUNNER_IMAGE = "coding-practice-runner:latest"
RUNNER_LABEL = "coding-practice.runner"
MAX_RESULT_BYTES = 512 * 1024
WALL_CLOCK_SLACK_SECONDS = 3
WALL_CLOCK_CAP_SECONDS = 30
STATUS_CACHE_SECONDS = 10
# A wait that fails this close to the deadline still counts as running out of time.
DEADLINE_TOLERANCE_SECONDS = 0.1

UNREACHABLE_REASON = "Docker is not reachable"
REFUSED_REASON = "Docker refused to run the container"
IMAGE_MISSING_REASON = f"the runner image {RUNNER_IMAGE} is missing"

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
# Every way a Docker call fails: refused requests, lost or silent connections, the
# raw stdin socket (OSError) and the log stream (urllib3).
_DOCKER_ERRORS = (
    DockerException,
    requests.exceptions.RequestException,
    urllib3.exceptions.HTTPError,
    OSError,
)


def build_payload(
    exercise: Exercise,
    kind: Kind,
    code: str,
) -> dict[str, Any]:
    """Build what the harness reads on stdin. Expected outputs are left out.

    Args:
        exercise: The exercise to run.
        kind: ``run`` sends the samples; ``submit`` adds the hidden cases.
        code: The user's code.

    Returns:
        ``{code, timeLimitMs, support, cases}``, each case ``{index, function, args}``.
    """
    return {
        "code": code,
        "timeLimitMs": exercise.meta.time_limit_ms,
        "support": exercise.meta.support,
        "cases": [
            {
                "index": index,
                "function": exercise.function_for(case=case),
                "args": case.args,
            }
            for index, case in enumerate(exercise.cases(kind=kind))
        ],
    }


def wall_clock_seconds(
    exercise: Exercise,
    kind: Kind,
) -> float:
    """Work out how long the whole container may run.

    Args:
        exercise: The exercise to run.
        kind: ``run`` or ``submit``.

    Returns:
        The sum of the case limits plus the slack, capped.
    """
    cases = len(exercise.cases(kind=kind))
    return min(
        cases * exercise.meta.time_limit_ms / 1000 + WALL_CLOCK_SLACK_SECONDS,
        WALL_CLOCK_CAP_SECONDS,
    )


def container_options() -> dict[str, Any]:
    """List every runner container setting, in one place.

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
        "environment": {},
        "labels": {RUNNER_LABEL: "1"},
        "stdin_open": True,
        "tty": False,
    }


def parse_results(raw: bytes) -> list[HarnessResult] | None:
    """Parse the harness's result lines.

    Args:
        raw: The container's stdout.

    Returns:
        The results, or None when the output is oversized, not UTF-8, has a line
        that is not a valid result, or repeats an index.
    """
    if len(raw) > MAX_RESULT_BYTES:
        return None
    try:
        text = raw.decode(encoding="utf-8")
    except UnicodeDecodeError:
        return None
    results: list[HarnessResult] = []
    seen: set[int] = set()
    for line in text.splitlines():
        if not line.strip():
            continue
        try:
            result = HarnessResult.model_validate_json(json_data=line)
        except ValidationError:
            return None
        if result.index in seen:
            return None
        seen.add(result.index)
        results.append(result)
    return results


class Sandbox(Protocol):
    """Runs payloads in the code runner; the API depends on this, not on Docker."""

    def status(self) -> RunnerStatus:
        """Report whether the runner can run code.

        Returns:
            The runner's availability.
        """
        ...

    def run(
        self,
        payload: dict[str, Any],
        wall_clock: float,
    ) -> SandboxOutput:
        """Run one payload in a fresh container.

        Args:
            payload: What the harness reads on stdin.
            wall_clock: Seconds the container may run, from its start.

        Returns:
            The parsed results and how the container ended.

        Raises:
            RunnerUnavailableError: If the runner fails at any point in the run.
        """
        ...


class DockerSandbox:
    """The sandbox backed by Docker, reached through a client factory.

    Nothing connects until the first ``status`` or ``run``.
    """

    def __init__(
        self,
        client_factory: Callable[[], DockerClient],
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        """Keep the factory; the client is created on first use.

        Args:
            client_factory: Builds a Docker client, for example ``docker.from_env``.
            clock: Monotonic seconds, for the status cache and the wall clock.
        """
        # Guards the client and the cached status, which every request thread shares.
        # Held only to read or set them (and to create the client), never in a run.
        self._lock = threading.Lock()
        self._client_factory = client_factory
        self._clock = clock
        self._client: DockerClient | None = None
        self._status: RunnerStatus | None = None
        self._status_at = 0.0

    def _get_client(self) -> DockerClient:
        """Return the Docker client, creating it the first time.

        Returns:
            The client.

        Raises:
            DockerException: If Docker can't be reached.
        """
        with self._lock:
            if self._client is None:
                self._client = self._client_factory()
            return self._client

    def status(self) -> RunnerStatus:
        """Ping Docker and look for the runner image, caching the answer for 10 s.

        Returns:
            The runner's availability, with a reason when it is unavailable.
        """
        now = self._clock()
        with self._lock:
            if (
                self._status is not None
                and now - self._status_at < STATUS_CACHE_SECONDS
            ):
                return self._status
        try:
            client = self._get_client()
            client.ping()
            client.images.get(name=RUNNER_IMAGE)
            status = RunnerStatus(
                available=True,
                reason=None,
            )
        except ImageNotFound:
            logger.warning("Runner image %s is missing", RUNNER_IMAGE)
            status = RunnerStatus(
                available=False,
                reason=IMAGE_MISSING_REASON,
            )
        except _DOCKER_ERRORS:
            logger.warning(
                "Docker did not answer the status check",
                exc_info=True,
            )
            status = RunnerStatus(
                available=False,
                reason=UNREACHABLE_REASON,
            )
        with self._lock:
            self._status = status
            self._status_at = now
        return status

    def _forget_status(self) -> None:
        """Drop the cached status, so the next check asks Docker."""
        with self._lock:
            self._status = None

    def _create(self, client: DockerClient) -> str:
        """Create the runner container with every setting.

        Args:
            client: The Docker client.

        Returns:
            The container's id.

        Raises:
            ImageNotFound: If the runner image is missing.
            APIError: If Docker refuses a setting.
            requests.exceptions.RequestException: If Docker stops answering.
        """
        options = container_options()
        host_config = client.api.create_host_config(
            **{
                key: value
                for key, value in options.items()
                if key not in _CONTAINER_KEYS
            }
        )
        created = client.api.create_container(
            image=RUNNER_IMAGE,
            host_config=host_config,
            **{key: value for key, value in options.items() if key in _CONTAINER_KEYS},
        )
        container_id: str = created["Id"]
        return container_id

    def _remove(
        self,
        client: DockerClient,
        container_id: str,
    ) -> None:
        """Remove a container, logging a failure instead of raising it.

        The run's result, or the error that ended it, matters more than the cleanup.

        Args:
            client: The Docker client.
            container_id: The container to remove, running or not.
        """
        try:
            client.api.remove_container(
                container=container_id,
                force=True,
            )
        except _DOCKER_ERRORS:
            logger.warning(
                "Could not remove runner container %s",
                container_id,
                exc_info=True,
            )

    def run(
        self,
        payload: dict[str, Any],
        wall_clock: float,
    ) -> SandboxOutput:
        """Run one payload in a fresh container, and always remove it.

        A failure also clears the cached status, so the next check asks Docker again.

        Args:
            payload: What the harness reads on stdin.
            wall_clock: Seconds the container may run, counted from just before
                it starts.

        Returns:
            The parsed results and how the container ended.

        Raises:
            RunnerUnavailableError: If the image is missing, or Docker fails at
                any point in the run.
        """
        try:
            client = self._get_client()
            container_id = self._create(client=client)
            try:
                return self._run_created(
                    client=client,
                    container_id=container_id,
                    payload=payload,
                    wall_clock=wall_clock,
                )
            finally:
                self._remove(
                    client=client,
                    container_id=container_id,
                )
        except ImageNotFound as error:
            self._forget_status()
            logger.warning("Runner image %s is missing", RUNNER_IMAGE)
            raise RunnerUnavailableError(reason=IMAGE_MISSING_REASON) from error
        except _DOCKER_ERRORS as error:
            self._forget_status()
            # Log the cause: the reason doesn't say what was refused or what failed.
            logger.warning(
                "Docker failed during a run",
                exc_info=True,
            )
            # An APIError is Docker's own answer, so Docker was reachable.
            refused = isinstance(error, APIError)
            raise RunnerUnavailableError(
                reason=REFUSED_REASON if refused else UNREACHABLE_REASON
            ) from error

    def _run_created(
        self,
        client: DockerClient,
        container_id: str,
        payload: dict[str, Any],
        wall_clock: float,
    ) -> SandboxOutput:
        """Start a created container, feed it the payload, and collect its results.

        Args:
            client: The Docker client.
            container_id: The created container.
            payload: What the harness reads on stdin.
            wall_clock: Seconds the container may run, from its start.

        Returns:
            The parsed results and how the container ended.

        Raises:
            DockerException: If Docker refuses a call or cannot be used.
            requests.exceptions.RequestException: If Docker stops answering.
            urllib3.exceptions.HTTPError: If the output stream is cut.
            OSError: If the payload cannot be sent.
        """
        api = client.api
        # Attach before starting, so no stdin is lost.
        attached = api.attach_socket(
            container=container_id,
            params={"stdin": 1, "stream": 1},
        )
        raw_socket = getattr(attached, "_sock", attached)
        try:
            deadline = self._clock() + wall_clock
            api.start(container=container_id)
            raw_socket.sendall(json.dumps(payload).encode(encoding="utf-8"))
            # Half-close: the harness reads stdin to EOF.
            raw_socket.shutdown(socket.SHUT_WR)
        finally:
            # Close the HTTP response that docker-py keeps on the socket first;
            # left to the garbage collector, it flushes an already-closed file.
            response = getattr(attached, "_response", None)
            if response is not None:
                response.close()
            attached.close()
            raw_socket.close()
        ended: Literal["exited", "wall_clock", "oom"] = "exited"
        try:
            # The stubs say int, but the timeout goes to requests, which takes
            # fractions of a second.
            api.wait(
                container=container_id,
                timeout=max(deadline - self._clock(), 0.001),  # type: ignore[arg-type]
            )
        except (
            requests.exceptions.ReadTimeout,
            requests.exceptions.ConnectionError,
        ):
            # docker-py raises either one for a timeout, but a lost connection raises
            # them too: only the clock says whether the user's code ran out of time.
            if self._clock() < deadline - DEADLINE_TOLERANCE_SECONDS:
                raise
            ended = "wall_clock"
            try:
                api.kill(container=container_id)
            except APIError as error:
                # 409: it exited on its own just as the clock ran out.
                if error.status_code != HTTPStatus.CONFLICT:
                    raise
        if ended == "exited":
            state = api.inspect_container(container=container_id)["State"]
            if state.get("OOMKilled"):
                ended = "oom"
        raw = self._read_stdout(
            client=client,
            container_id=container_id,
        )
        if raw is not None and ended != "exited":
            # A killed harness may have been cut off mid-line; keep whole lines.
            raw = raw[: raw.rfind(b"\n") + 1]
        results = None if raw is None else parse_results(raw=raw)
        if results is None:
            return SandboxOutput(
                results=[],
                ended="malformed",
            )
        return SandboxOutput(
            results=results,
            ended=ended,
        )

    def _read_stdout(
        self,
        client: DockerClient,
        container_id: str,
    ) -> bytes | None:
        """Read the container's stdout, stopping past the result limit.

        Args:
            client: The Docker client.
            container_id: The stopped container.

        Returns:
            The bytes read, or None when they exceed ``MAX_RESULT_BYTES``.
        """
        stream = client.api.logs(
            container=container_id,
            stdout=True,
            stderr=False,
            stream=True,
            follow=False,
        )
        chunks: list[bytes] = []
        size = 0
        try:
            for chunk in stream:
                size += len(chunk)
                if size > MAX_RESULT_BYTES:
                    return None
                chunks.append(chunk)
        finally:
            close = getattr(stream, "close", None)
            if close is not None:
                close()
        return b"".join(chunks)
