"""Run code through the runner service, which alone can reach Docker."""

import logging
from http import HTTPStatus
from typing import Any

import requests
from pydantic import ValidationError

from exceptions import (
    RunnerBusyError,
    RunnerUnavailableError,
)
from services.models import (
    RunFailure,
    RunnerStatus,
    RunRequest,
    SandboxOutput,
)

logger = logging.getLogger(__name__)

CONNECT_TIMEOUT_SECONDS = 2
# Longer than the service waits for Docker on a status check.
STATUS_TIMEOUT_SECONDS = 35
# What a run may take beyond its wall clock: the wait for a free sandbox, and Docker
# creating, starting, stopping and removing the container.
RUN_MARGIN_SECONDS = 120

SERVICE_DOWN_REASON = "the runner service is not reachable"


class RemoteSandbox:
    """The sandbox behind the runner service's two routes."""

    def __init__(self, url: str) -> None:
        """Keep the address; nothing connects until the first call.

        Args:
            url: The service's base URL.
        """
        self._url = url

    def status(self) -> RunnerStatus:
        """Ask whether the runner can run code.

        Returns:
            The runner's availability; unavailable if the service doesn't answer.
        """
        try:
            response = requests.get(
                url=f"{self._url}/status",
                timeout=(CONNECT_TIMEOUT_SECONDS, STATUS_TIMEOUT_SECONDS),
            )
            response.raise_for_status()
            return RunnerStatus.model_validate_json(json_data=response.content)
        except requests.RequestException, ValidationError:
            logger.warning(
                "The runner service did not answer the status check",
                exc_info=True,
            )
            return RunnerStatus(
                available=False,
                reason=SERVICE_DOWN_REASON,
            )

    def run(
        self,
        payload: dict[str, Any],
        wall_clock: float,
    ) -> SandboxOutput:
        """Run one payload in a fresh container.

        Args:
            payload: What the runner reads on stdin.
            wall_clock: Seconds the container may run, from its start.

        Returns:
            The parsed results and how the container ended.

        Raises:
            RunnerBusyError: If no sandbox was free in time.
            RunnerUnavailableError: If the runner or the service fails.
        """
        try:
            response = requests.post(
                url=f"{self._url}/run",
                json=RunRequest(
                    payload=payload,
                    wall_clock=wall_clock,
                ).model_dump(mode="json"),
                timeout=(CONNECT_TIMEOUT_SECONDS, wall_clock + RUN_MARGIN_SECONDS),
            )
            if response.status_code == HTTPStatus.SERVICE_UNAVAILABLE:
                failure = RunFailure.model_validate_json(json_data=response.content)
                if failure.reason is None:
                    raise RunnerBusyError
                raise RunnerUnavailableError(reason=failure.reason)
            response.raise_for_status()
            return SandboxOutput.model_validate_json(json_data=response.content)
        except (requests.RequestException, ValidationError) as error:
            logger.warning(
                "The runner service failed during a run",
                exc_info=True,
            )
            raise RunnerUnavailableError(reason=SERVICE_DOWN_REASON) from error
