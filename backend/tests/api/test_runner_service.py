"""The app's client and the runner service, talking over real local HTTP."""

import socket
import threading
import time
from collections.abc import Iterator
from typing import Any

import pytest
import requests
import uvicorn
from fastapi import FastAPI
from fastapi.testclient import TestClient

from exceptions import (
    RunnerBusyError,
    RunnerUnavailableError,
)
from runner_service.docker_sandbox import DockerSandbox
from runner_service.main import create_app
from services.models import (
    HarnessResult,
    SandboxOutput,
)
from services.remote_sandbox import RemoteSandbox
from tests.helpers import (
    FakeSandbox,
    ok_result,
)


@pytest.fixture
def service(monkeypatch: pytest.MonkeyPatch) -> FastAPI:
    """The service with a fake sandbox, so nothing needs Docker."""
    monkeypatch.setenv(
        name="RUNNER_OWNER",
        value="tests",
    )
    monkeypatch.setattr(
        target=DockerSandbox,
        name="remove_leftovers",
        value=lambda self: None,
    )
    return create_app()


@pytest.fixture
def url(service: FastAPI) -> Iterator[str]:
    """The base URL of the running service."""
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        server = uvicorn.Server(
            config=uvicorn.Config(
                app=service,
                log_level="warning",
            )
        )
        thread = threading.Thread(
            target=server.run,
            kwargs={"sockets": [listener]},
        )
        thread.start()
        deadline = time.monotonic() + 10
        while not server.started and time.monotonic() < deadline:
            time.sleep(0.01)
        try:
            yield f"http://127.0.0.1:{listener.getsockname()[1]}"
        finally:
            server.should_exit = True
            thread.join(timeout=10)


def run(url: str) -> SandboxOutput:
    """Run a small payload through the client."""
    return RemoteSandbox(url=url).run(
        payload={"code": "x = 1", "cases": []},
        wall_clock=5,
    )


def test_results_arrive_unchanged(
    service: FastAPI,
    url: str,
) -> None:
    output = SandboxOutput(
        results=[
            ok_result(
                index=0,
                value={"snake_key": [1, 2.5, None, "é\0", 10**50]},
                stdout="hi\n",
            ),
            HarnessResult(
                index=1,
                status="timeout",
                duration_ms=1000,
                load_failed=True,
            ),
        ],
        ended="oom",
    )
    service.state.sandbox = FakeSandbox(outputs=[output])
    assert run(url=url) == output


@pytest.mark.parametrize("available", [True, False])
def test_status_arrives(
    service: FastAPI,
    url: str,
    available: bool,
) -> None:
    service.state.sandbox = FakeSandbox(available=available)
    status = RemoteSandbox(url=url).status()
    assert status == service.state.sandbox.status()


def test_busy_arrives_as_busy(
    service: FastAPI,
    url: str,
) -> None:
    service.state.sandbox = FakeSandbox(error=RunnerBusyError())
    with pytest.raises(RunnerBusyError):
        run(url=url)


def test_unavailable_arrives_with_its_reason(
    service: FastAPI,
    url: str,
) -> None:
    service.state.sandbox = FakeSandbox(error=RunnerUnavailableError(reason="no image"))
    with pytest.raises(RunnerUnavailableError) as raised:
        run(url=url)
    assert raised.value.reason == "no image"


def test_a_crash_in_the_service_is_unavailable(
    service: FastAPI,
    url: str,
) -> None:
    service.state.sandbox = FakeSandbox(outputs=[])
    with pytest.raises(RunnerUnavailableError) as raised:
        run(url=url)
    assert raised.value.reason == "the runner service is not reachable"


@pytest.mark.parametrize(
    "body",
    ['{"detail": "x"}', "[]", "busy"],
    ids=["other-object", "list", "text"],
)
def test_an_unexpected_503_is_unavailable(
    body: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    response = requests.Response()
    response.status_code = 503
    response._content = body.encode()
    monkeypatch.setattr(
        target=requests,
        name="post",
        value=lambda **kwargs: response,
    )
    with pytest.raises(RunnerUnavailableError) as raised:
        run(url="http://unused")
    assert raised.value.reason == "the runner service is not reachable"


def test_no_service_is_unavailable() -> None:
    # Nothing listens on port 1.
    nowhere = "http://127.0.0.1:1"
    status = RemoteSandbox(url=nowhere).status()
    assert (status.available, status.reason) == (
        False,
        "the runner service is not reachable",
    )
    with pytest.raises(RunnerUnavailableError):
        run(url=nowhere)


@pytest.mark.parametrize(
    "body",
    [
        {"payload": {}, "wallClock": 31},
        {"payload": {}, "wallClock": 0},
        {"payload": {}},
        {"payload": {}, "wallClock": 5, "image": "other"},
        {"payload": {}, "wallClock": 5, "privileged": True},
    ],
    ids=["too-long", "zero", "no-limit", "image", "setting"],
)
def test_a_run_takes_only_a_payload_and_a_limit(
    service: FastAPI,
    url: str,
    body: dict[str, Any],
) -> None:
    service.state.sandbox = FakeSandbox()
    response = requests.post(
        url=f"{url}/run",
        json=body,
        timeout=5,
    )
    assert response.status_code == 422
    assert service.state.sandbox.runs == 0


def test_there_are_only_two_routes(url: str) -> None:
    for path in ("/docs", "/openapi.json", "/containers/json", "/images/json"):
        assert (
            requests.get(
                url=f"{url}{path}",
                timeout=5,
            ).status_code
            == 404
        )


def test_the_service_cleans_up_when_it_starts(monkeypatch: pytest.MonkeyPatch) -> None:
    cleaned: list[str] = []
    monkeypatch.setenv(
        name="RUNNER_OWNER",
        value="tests",
    )
    monkeypatch.setattr(
        target=DockerSandbox,
        name="remove_leftovers",
        value=lambda self: cleaned.append(self._owner),
    )
    with TestClient(app=create_app()):
        assert cleaned == ["tests"]
