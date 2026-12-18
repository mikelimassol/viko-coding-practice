"""Run untrusted code in a fresh, locked-down runner container (PLAN.md §5).

This module is the only place that talks to Docker. Each Run or Submit gets its own
container: the payload goes in on stdin, one JSON result per case comes back on the
container's stdout, and the container is always removed.
"""

import json
import logging
import secrets
import socket
import threading
import time
from collections.abc import (
    Callable,
    Iterator,
)
from contextlib import contextmanager
from http import HTTPStatus
from typing import (
    Any,
    Literal,
)

import requests
import urllib3
from docker import DockerClient
from docker.errors import (
    APIError,
    DockerException,
    ImageNotFound,
    NotFound,
)

from exceptions import (
    RunnerBusyError,
    RunnerUnavailableError,
)
from runner_service.container import (
    CONTAINER_KEYS,
    OWNER_LABEL,
    RUNNER_IMAGE,
    container_options,
)
from runner_service.results import (
    MAX_RESULT_BYTES,
    parse_results,
)
from services.models import (
    RunnerStatus,
    SandboxOutput,
)

logger = logging.getLogger(__name__)

STATUS_CACHE_SECONDS = 10
MAX_SANDBOXES = 2
SLOT_WAIT_SECONDS = 30
# How long the runner may take to read the payload.
SEND_TIMEOUT_SECONDS = 10
# A wait that fails this close to the deadline still counts as running out of time.
DEADLINE_TOLERANCE_SECONDS = 0.1

UNREACHABLE_REASON = "Docker is not reachable"
REFUSED_REASON = "Docker refused to run the container"
IMAGE_MISSING_REASON = f"the runner image {RUNNER_IMAGE} is missing"

# Every way a Docker call fails: refused requests, lost or silent connections, the
# raw stdin socket (OSError) and the log stream (urllib3).
_DOCKER_ERRORS = (
    DockerException,
    requests.exceptions.RequestException,
    urllib3.exceptions.HTTPError,
    OSError,
)


class DockerSandbox:
    """The sandbox backed by Docker, reached through a client factory.

    Nothing connects until the first ``status`` or ``run``.
    """

    def __init__(
        self,
        client_factory: Callable[[], DockerClient],
        owner: str,
        clock: Callable[[], float] = time.monotonic,
        slot_wait: float = SLOT_WAIT_SECONDS,
    ) -> None:
        """Keep the factory; the client is created on first use.

        Args:
            client_factory: Builds a Docker client, for example ``docker.from_env``.
            owner: Labels this sandbox's containers. Two sandboxes on one Docker
                need different owners, or each would clean up the other's.
            clock: Monotonic seconds, for the status cache and the wall clock.
            slot_wait: Seconds a run waits for one of the ``MAX_SANDBOXES``.
        """
        self._owner = owner
        self._slots = threading.BoundedSemaphore(value=MAX_SANDBOXES)
        self._slot_wait = slot_wait
        # Guards the client and the cached status, which every request thread shares.
        # Held only to read or set them, never while Docker is answering.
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
            if self._client is not None:
                return self._client
        client = self._client_factory()
        with self._lock:
            if self._client is None:
                self._client = client
                return client
            winner = self._client
        # Another thread connected at the same time; everyone uses the first client.
        client.close()
        return winner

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

    @contextmanager
    def _slot(self) -> Iterator[None]:
        """Hold one of the sandboxes, waiting for a free one if needed.

        Yields:
            Control while the sandbox is held.

        Raises:
            RunnerBusyError: If none was free in time.
        """
        if not self._slots.acquire(timeout=self._slot_wait):
            raise RunnerBusyError
        try:
            yield
        finally:
            self._slots.release()

    def remove_leftovers(self) -> None:
        """Remove the containers an earlier process with this owner left behind.

        Call it before the first run. If Docker is down it only logs: the containers
        have stopped by themselves, and the next start tries again.
        """
        try:
            client = self._get_client()
            leftovers = client.api.containers(
                all=True,
                filters={"label": f"{OWNER_LABEL}={self._owner}"},
            )
        except _DOCKER_ERRORS:
            logger.warning(
                "Could not look for leftover runner containers",
                exc_info=True,
            )
            return
        for container in leftovers:
            self._remove(
                client=client,
                container=container["Id"],
            )

    def _create(
        self,
        client: DockerClient,
        name: str,
    ) -> None:
        """Create the runner container with every setting.

        Args:
            client: The Docker client.
            name: The container's name.

        Raises:
            ImageNotFound: If the runner image is missing.
            APIError: If Docker refuses a setting.
            requests.exceptions.RequestException: If Docker stops answering.
        """
        options = container_options(owner=self._owner)
        host_config = client.api.create_host_config(
            **{
                key: value
                for key, value in options.items()
                if key not in CONTAINER_KEYS
            }
        )
        client.api.create_container(
            image=RUNNER_IMAGE,
            name=name,
            host_config=host_config,
            **{key: value for key, value in options.items() if key in CONTAINER_KEYS},
        )

    def _remove(
        self,
        client: DockerClient,
        container: str,
    ) -> None:
        """Remove a container if it exists, logging a failure instead of raising it.

        The run's result, or the error that ended it, matters more than the cleanup.

        Args:
            client: The Docker client.
            container: The name or id of the container, running or not.
        """
        try:
            client.api.remove_container(
                container=container,
                force=True,
            )
        except NotFound:
            pass
        except _DOCKER_ERRORS:
            logger.warning(
                "Could not remove runner container %s",
                container,
                exc_info=True,
            )

    def run(
        self,
        payload: dict[str, Any],
        wall_clock: float,
    ) -> SandboxOutput:
        """Run one payload in a fresh container, and always remove it.

        Waiting for a free sandbox comes first and never counts toward a limit. A
        failure also clears the cached status, so the next check asks Docker again.

        Args:
            payload: What the harness reads on stdin.
            wall_clock: Seconds the container may run, counted from just before
                it starts.

        Returns:
            The parsed results and how the container ended.

        Raises:
            RunnerBusyError: If no sandbox was free in time.
            RunnerUnavailableError: If the image is missing, or Docker fails at
                any point in the run.
        """
        with self._slot():
            return self._run_in_container(
                payload=payload,
                wall_clock=wall_clock,
            )

    def _run_in_container(
        self,
        payload: dict[str, Any],
        wall_clock: float,
    ) -> SandboxOutput:
        """Create, use and remove one container, turning failures into one error.

        Args:
            payload: What the runner reads on stdin.
            wall_clock: Seconds the container may run.

        Returns:
            The parsed results and how the container ended.

        Raises:
            RunnerUnavailableError: If the image is missing, or Docker fails.
        """
        # Named here, so it can be removed even if Docker's answer to the create call
        # is lost.
        name = f"coding-practice-run-{secrets.token_hex(8)}"
        try:
            client = self._get_client()
            try:
                self._create(
                    client=client,
                    name=name,
                )
                return self._run_created(
                    client=client,
                    container_id=name,
                    payload=payload,
                    wall_clock=wall_clock,
                )
            finally:
                self._remove(
                    client=client,
                    container=name,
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
            container_id: The created container's name.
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
            raw_socket.settimeout(SEND_TIMEOUT_SECONDS)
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
            container_id: The stopped container's name.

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
