"""The runner service's sandbox, against a fake Docker client."""

import json
import threading
import time
from collections.abc import Iterator
from typing import (
    Any,
    cast,
)

import pytest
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
    OWNER_LABEL,
    RUNNER_IMAGE,
    container_options,
)
from runner_service.docker_sandbox import (
    SEND_TIMEOUT_SECONDS,
    DockerSandbox,
)
from runner_service.results import (
    MAX_RESULT_BYTES,
    parse_results,
)
from tests.helpers import FakeClock

OWNER = "tests"


class FakeSocket:
    """The raw socket behind an attach: records what was sent."""

    def __init__(self, send_error: Exception | None) -> None:
        self.send_error = send_error
        self.sent = b""
        self.shut_down = False
        self.closed = False
        self.timeout: float | None = None

    def settimeout(self, value: float) -> None:
        self.timeout = value

    def sendall(self, data: bytes) -> None:
        if self.send_error is not None:
            raise self.send_error
        self.sent += data

    def shutdown(self, how: int) -> None:
        self.shut_down = True

    def close(self) -> None:
        self.closed = True


class FakeAttach:
    """What ``attach_socket`` returns: a wrapper around the raw socket."""

    def __init__(self, send_error: Exception | None) -> None:
        self._sock = FakeSocket(send_error=send_error)

    def close(self) -> None:
        self._sock.close()


class FakeAPI:
    """The low-level API, with scripted answers and a record of every call."""

    def __init__(
        self,
        clock: FakeClock,
        logs: bytes = b"",
        wait_error: Exception | None = None,
        logs_error: Exception | None = None,
        create_error: Exception | None = None,
        start_error: Exception | None = None,
        send_error: Exception | None = None,
        kill_error: Exception | None = None,
        remove_error: Exception | None = None,
        wait_seconds: float = 0,
        oom: bool = False,
    ) -> None:
        self.clock = clock
        self.logs_data = logs
        self.wait_error = wait_error
        self.logs_error = logs_error
        self.create_error = create_error
        self.start_error = start_error
        self.kill_error = kill_error
        self.remove_error = remove_error
        self.wait_seconds = wait_seconds
        self.oom = oom
        self.host_config: dict[str, Any] = {}
        self.container_config: dict[str, Any] = {}
        self.attach = FakeAttach(send_error=send_error)
        self.started_at: float | None = None
        self.attached_before_start = False
        self.wait_timeout: float | None = None
        self.killed = False
        self.removed = False
        self.removed_names: list[str] = []
        self.leftovers: list[dict[str, str]] = []
        self.listed: dict[str, Any] = {}

    def containers(self, **kwargs: Any) -> list[dict[str, str]]:
        self.listed = kwargs
        return self.leftovers

    def create_host_config(self, **kwargs: Any) -> dict[str, Any]:
        self.host_config = kwargs
        return {"host": kwargs}

    def create_container(self, **kwargs: Any) -> dict[str, str]:
        self.container_config = kwargs
        if self.create_error is not None:
            raise self.create_error
        return {"Id": "c1"}

    def attach_socket(
        self,
        container: str,
        params: dict[str, int],
    ) -> FakeAttach:
        self.attached_before_start = self.started_at is None
        return self.attach

    def start(self, container: str) -> None:
        if self.start_error is not None:
            raise self.start_error
        self.started_at = self.clock()

    def wait(
        self,
        container: str,
        timeout: float,
    ) -> dict[str, int]:
        self.wait_timeout = timeout
        self.clock.now += self.wait_seconds
        if self.wait_error is not None:
            raise self.wait_error
        return {"StatusCode": 0}

    def kill(self, container: str) -> None:
        self.killed = True
        if self.kill_error is not None:
            raise self.kill_error

    def inspect_container(self, container: str) -> dict[str, Any]:
        return {"State": {"OOMKilled": self.oom}}

    def logs(
        self,
        container: str,
        **kwargs: Any,
    ) -> Iterator[bytes]:
        if self.logs_error is not None:
            raise self.logs_error
        for start in range(0, len(self.logs_data), 64 * 1024):
            yield self.logs_data[start : start + 64 * 1024]

    def remove_container(
        self,
        container: str,
        force: bool,
    ) -> None:
        self.removed = force
        self.removed_names.append(container)
        if self.remove_error is not None:
            raise self.remove_error


class FakeImages:
    """The image collection: the runner image is present or missing."""

    def __init__(self, present: bool) -> None:
        self.present = present

    def get(self, name: str) -> object:
        if not self.present or name != RUNNER_IMAGE:
            raise ImageNotFound(name)
        return object()


class FakeDockerClient:
    """A Docker client stand-in that counts pings."""

    def __init__(
        self,
        api: FakeAPI,
        image_present: bool = True,
        ping_error: Exception | None = None,
    ) -> None:
        self.api = api
        self.ping_error = ping_error
        self.images = FakeImages(present=image_present)
        self.pings = 0
        self.closed = False

    def close(self) -> None:
        self.closed = True

    def ping(self) -> bool:
        self.pings += 1
        if self.ping_error is not None:
            raise self.ping_error
        return True


def sandbox_of(
    client: FakeDockerClient,
    clock: FakeClock | None = None,
    slot_wait: float = 5,
) -> DockerSandbox:
    return DockerSandbox(
        client_factory=lambda: cast(DockerClient, client),
        owner=OWNER,
        clock=clock or client.api.clock,
        slot_wait=slot_wait,
    )


def result_line(
    index: int,
    value: Any = 1,
) -> bytes:
    line = {"index": index, "status": "ok", "value": value, "durationMs": 1}
    return (json.dumps(line) + "\n").encode()


def test_container_options_apply_every_setting() -> None:
    options = container_options(owner=OWNER)
    assert options["network_mode"] == "none"
    assert options["user"] == "10001:10001"
    assert options["cap_drop"] == ["ALL"]
    assert options["security_opt"] == ["no-new-privileges"]
    assert options["privileged"] is False and options["read_only"] is True
    assert options["tmpfs"] == {"/tmp": "size=16m,noexec,nosuid"}
    assert options["mem_limit"] == options["memswap_limit"] == "256m"
    assert options["nano_cpus"] == 1_000_000_000 and options["pids_limit"] == 64
    assert {(u.name, u.soft, u.hard) for u in options["ulimits"]} == {
        ("nofile", 64, 64),
        ("fsize", 1_048_576, 1_048_576),
    }
    assert options["environment"] == {}
    assert options["log_config"] == {
        "Type": "json-file",
        "Config": {"max-size": "4m", "max-file": "1"},
    }
    assert options["labels"] == {OWNER_LABEL: OWNER}
    assert options["stdin_open"] is True and options["tty"] is False
    assert "volumes" not in options and "mounts" not in options
    assert "binds" not in options


def test_run_passes_every_setting_to_docker() -> None:
    api = FakeAPI(
        clock=FakeClock(),
        logs=result_line(index=0),
    )
    sandbox_of(client=FakeDockerClient(api=api)).run(
        payload={"cases": [{"index": 0}]},
        wall_clock=5,
    )
    assert {**api.host_config, **api.container_config} == {
        **container_options(owner=OWNER),
        "image": RUNNER_IMAGE,
        "name": api.removed_names[0],
        "host_config": {"host": api.host_config},
    }


def test_run_removes_the_container_on_success() -> None:
    api = FakeAPI(
        clock=FakeClock(),
        logs=result_line(index=0) + result_line(index=1),
    )
    output = sandbox_of(client=FakeDockerClient(api=api)).run(
        payload={"cases": []},
        wall_clock=5,
    )
    assert output.ended == "exited"
    assert [result.index for result in output.results] == [0, 1]
    assert api.attached_before_start
    assert json.loads(api.attach._sock.sent) == {"cases": []}
    assert api.attach._sock.shut_down and api.attach._sock.closed
    assert api.wait_timeout == 5
    assert api.removed and not api.killed


def test_wall_clock_counts_from_start() -> None:
    clock = FakeClock()
    api = FakeAPI(clock=clock)
    original_start = api.start

    def slow_start(container: str) -> None:
        original_start(container=container)
        clock.now += 2

    api.start = slow_start  # type: ignore[method-assign]
    sandbox_of(client=FakeDockerClient(api=api)).run(
        payload={},
        wall_clock=5,
    )
    assert api.wait_timeout == 3


def api_error(status: int) -> APIError:
    response = requests.Response()
    response.status_code = status
    return APIError(
        message="refused",
        response=response,
    )


@pytest.mark.parametrize(
    "failure",
    [
        {"start_error": requests.exceptions.ConnectionError("down")},
        {"start_error": requests.exceptions.ReadTimeout("no answer")},
        {"send_error": BrokenPipeError()},
        {"send_error": ConnectionResetError()},
        {"send_error": TimeoutError()},
        {"wait_error": requests.exceptions.ChunkedEncodingError("cut")},
        {"wait_error": api_error(status=500)},
        {"logs_error": urllib3.exceptions.ProtocolError("cut")},
        {"logs_error": DockerException("gone")},
    ],
    ids=lambda failure: "-".join(
        f"{stage}-{type(error).__name__}" for stage, error in failure.items()
    ),
)
def test_docker_failure_during_a_run_is_runner_unavailable(
    failure: dict[str, Any],
    caplog: pytest.LogCaptureFixture,
) -> None:
    api = FakeAPI(
        clock=FakeClock(),
        **failure,
    )
    with pytest.raises(RunnerUnavailableError) as raised:
        sandbox_of(client=FakeDockerClient(api=api)).run(
            payload={},
            wall_clock=5,
        )
    (error,) = failure.values()
    refused = isinstance(error, APIError)
    assert raised.value.reason == (
        "Docker refused to run the container" if refused else "Docker is not reachable"
    )
    assert raised.value.__cause__ is error
    # The log names the cause, so a rejected setting can be diagnosed.
    assert any(r.exc_info and r.exc_info[1] is error for r in caplog.records)
    assert api.removed and api.attach._sock.closed


def test_failed_removal_does_not_hide_the_start_failure(
    caplog: pytest.LogCaptureFixture,
) -> None:
    start_error = requests.exceptions.ConnectionError("down")
    api = FakeAPI(
        clock=FakeClock(),
        start_error=start_error,
        remove_error=requests.exceptions.ConnectionError("still down"),
    )
    with pytest.raises(RunnerUnavailableError) as raised:
        sandbox_of(client=FakeDockerClient(api=api)).run(
            payload={},
            wall_clock=5,
        )
    assert raised.value.__cause__ is start_error
    assert api.removed_names[0] in caplog.text


def test_failed_removal_keeps_the_result(caplog: pytest.LogCaptureFixture) -> None:
    api = FakeAPI(
        clock=FakeClock(),
        logs=result_line(index=0),
        remove_error=requests.exceptions.ConnectionError("down"),
    )
    output = sandbox_of(client=FakeDockerClient(api=api)).run(
        payload={},
        wall_clock=5,
    )
    assert output.ended == "exited"
    assert [result.index for result in output.results] == [0]
    assert api.removed_names[0] in caplog.text


def test_docker_error_before_start_is_runner_unavailable() -> None:
    api = FakeAPI(
        clock=FakeClock(),
        create_error=DockerException("gone"),
    )
    with pytest.raises(RunnerUnavailableError) as raised:
        sandbox_of(client=FakeDockerClient(api=api)).run(
            payload={},
            wall_clock=5,
        )
    assert raised.value.reason == "Docker is not reachable"
    assert api.started_at is None


def test_missing_image_on_create_is_runner_unavailable() -> None:
    api = FakeAPI(
        clock=FakeClock(),
        create_error=ImageNotFound("no image"),
    )
    with pytest.raises(RunnerUnavailableError) as raised:
        sandbox_of(client=FakeDockerClient(api=api)).run(
            payload={},
            wall_clock=5,
        )
    assert raised.value.reason == (
        "the runner image coding-practice-runner:latest is missing"
    )


def test_unreachable_client_on_run_is_runner_unavailable() -> None:
    def factory() -> DockerClient:
        raise DockerException("Error while fetching server API version")

    sandbox = DockerSandbox(
        client_factory=factory,
        owner=OWNER,
        clock=FakeClock(),
    )
    with pytest.raises(RunnerUnavailableError):
        sandbox.run(
            payload={},
            wall_clock=5,
        )


@pytest.mark.parametrize(
    "wait_error",
    [
        requests.exceptions.ReadTimeout(),
        requests.exceptions.ConnectionError("Read timed out."),
    ],
    ids=["read-timeout", "connection-error"],
)
@pytest.mark.parametrize(
    "kill_error",
    [None, api_error(status=409)],
    ids=["killed", "already-exited"],
)
def test_wait_timeout_kills_and_reports_wall_clock(
    wait_error: Exception,
    kill_error: Exception | None,
) -> None:
    api = FakeAPI(
        clock=FakeClock(),
        logs=result_line(index=0) + b'{"index": 1, "sta',
        wait_error=wait_error,
        wait_seconds=5,
        kill_error=kill_error,
    )
    output = sandbox_of(client=FakeDockerClient(api=api)).run(
        payload={},
        wall_clock=5,
    )
    assert output.ended == "wall_clock"
    assert [result.index for result in output.results] == [0]
    assert api.killed and api.removed


@pytest.mark.parametrize(
    "wait_error",
    [
        requests.exceptions.ReadTimeout(),
        requests.exceptions.ConnectionError("refused"),
    ],
    ids=["read-timeout", "connection-error"],
)
def test_wait_failure_before_the_deadline_is_runner_unavailable(
    wait_error: Exception,
) -> None:
    api = FakeAPI(
        clock=FakeClock(),
        wait_error=wait_error,
        wait_seconds=2,
    )
    with pytest.raises(RunnerUnavailableError) as raised:
        sandbox_of(client=FakeDockerClient(api=api)).run(
            payload={},
            wall_clock=5,
        )
    assert raised.value.__cause__ is wait_error
    assert api.removed


@pytest.mark.parametrize(
    "kill_error",
    [api_error(status=500), requests.exceptions.ConnectionError("down")],
    ids=["api-error", "connection-error"],
)
def test_failed_kill_is_runner_unavailable(kill_error: Exception) -> None:
    api = FakeAPI(
        clock=FakeClock(),
        wait_error=requests.exceptions.ReadTimeout(),
        wait_seconds=5,
        kill_error=kill_error,
    )
    with pytest.raises(RunnerUnavailableError) as raised:
        sandbox_of(client=FakeDockerClient(api=api)).run(
            payload={},
            wall_clock=5,
        )
    assert raised.value.__cause__ is kill_error
    assert api.removed


def test_oom_killed_reports_oom() -> None:
    api = FakeAPI(
        clock=FakeClock(),
        logs=result_line(index=0),
        oom=True,
    )
    output = sandbox_of(client=FakeDockerClient(api=api)).run(
        payload={},
        wall_clock=5,
    )
    assert output.ended == "oom"
    assert [result.index for result in output.results] == [0]
    assert api.removed


@pytest.mark.parametrize(
    "logs",
    [
        result_line(
            index=0,
            value="x" * MAX_RESULT_BYTES,
        ),
        result_line(index=0) + b"not json\n",
        result_line(index=0) + result_line(index=0),
        b'{"index": 0, "status": "ok", "durationMs": 1}\n\xff\xfe\n',
    ],
    ids=[
        "oversized",
        "garbled",
        "duplicate",
        "not-utf8",
    ],
)
def test_oversized_or_garbled_output_is_malformed(logs: bytes) -> None:
    api = FakeAPI(
        clock=FakeClock(),
        logs=logs,
    )
    output = sandbox_of(client=FakeDockerClient(api=api)).run(
        payload={},
        wall_clock=5,
    )
    assert output.ended == "malformed"
    assert output.results == []
    assert api.removed


def test_parse_results_accepts_blank_output() -> None:
    assert parse_results(raw=b"") == []


def test_status_caches_for_ten_seconds() -> None:
    clock = FakeClock()
    client = FakeDockerClient(api=FakeAPI(clock=clock))
    sandbox = sandbox_of(
        client=client,
        clock=clock,
    )
    assert sandbox.status().available
    clock.now += 9
    assert sandbox.status().available
    assert client.pings == 1
    clock.now += 2
    sandbox.status()
    assert client.pings == 2


def test_status_reports_missing_image() -> None:
    client = FakeDockerClient(
        api=FakeAPI(clock=FakeClock()),
        image_present=False,
    )
    status = sandbox_of(client=client).status()
    assert not status.available
    assert status.reason == "the runner image coding-practice-runner:latest is missing"


def test_status_reports_docker_unreachable() -> None:
    def factory() -> DockerClient:
        raise DockerException("Error while fetching server API version")

    status = DockerSandbox(
        client_factory=factory,
        owner=OWNER,
        clock=FakeClock(),
    ).status()
    assert not status.available
    assert status.reason == "Docker is not reachable"


def test_status_reports_a_daemon_that_never_answers() -> None:
    client = FakeDockerClient(
        api=FakeAPI(clock=FakeClock()),
        ping_error=requests.exceptions.ReadTimeout(),
    )
    status = sandbox_of(client=client).status()
    assert not status.available
    assert status.reason == "Docker is not reachable"


def test_refused_create_says_docker_refused() -> None:
    api = FakeAPI(
        clock=FakeClock(),
        create_error=api_error(status=400),
    )
    with pytest.raises(RunnerUnavailableError) as raised:
        sandbox_of(client=FakeDockerClient(api=api)).run(
            payload={},
            wall_clock=5,
        )
    assert raised.value.reason == "Docker refused to run the container"


@pytest.mark.parametrize(
    "create_error",
    [DockerException("gone"), ImageNotFound("no image"), api_error(status=500)],
    ids=["unreachable", "missing-image", "refused"],
)
def test_failed_run_clears_the_cached_status(create_error: Exception) -> None:
    client = FakeDockerClient(
        api=FakeAPI(
            clock=FakeClock(),
            create_error=create_error,
        ),
    )
    sandbox = sandbox_of(client=client)
    assert sandbox.status().available
    with pytest.raises(RunnerUnavailableError):
        sandbox.run(
            payload={},
            wall_clock=5,
        )
    client.images.present = False
    assert not sandbox.status().available
    assert client.pings == 2


def test_concurrent_first_calls_share_one_client() -> None:
    api = FakeAPI(clock=FakeClock())
    created: list[FakeDockerClient] = []

    def slow_factory() -> DockerClient:
        client = FakeDockerClient(api=api)
        time.sleep(0.05)
        created.append(client)
        return cast(DockerClient, client)

    sandbox = DockerSandbox(
        client_factory=slow_factory,
        owner=OWNER,
        clock=FakeClock(),
    )
    threads = [threading.Thread(target=sandbox.status) for _ in range(4)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=5)
    assert len([client for client in created if not client.closed]) == 1


def test_connecting_to_a_hung_docker_does_not_hold_the_lock() -> None:
    connecting, release = threading.Event(), threading.Event()

    def hung_factory() -> DockerClient:
        connecting.set()
        release.wait(timeout=5)
        raise DockerException("no answer")

    sandbox = DockerSandbox(
        client_factory=hung_factory,
        owner=OWNER,
        clock=FakeClock(),
    )
    checker = threading.Thread(target=sandbox.status)
    checker.start()
    assert connecting.wait(timeout=5)
    assert sandbox._lock.acquire(timeout=1)
    sandbox._lock.release()
    release.set()
    checker.join(timeout=5)


def test_sending_the_payload_has_a_time_limit() -> None:
    api = FakeAPI(clock=FakeClock())
    sandbox_of(client=FakeDockerClient(api=api)).run(
        payload={},
        wall_clock=5,
    )
    assert api.attach._sock.timeout == SEND_TIMEOUT_SECONDS


def test_a_container_whose_create_answer_was_lost_is_removed() -> None:
    api = FakeAPI(
        clock=FakeClock(),
        create_error=requests.exceptions.ReadTimeout(),
    )
    with pytest.raises(RunnerUnavailableError):
        sandbox_of(client=FakeDockerClient(api=api)).run(
            payload={},
            wall_clock=5,
        )
    assert api.removed_names == [api.container_config["name"]]


def test_removing_a_container_that_was_never_created_is_quiet(
    caplog: pytest.LogCaptureFixture,
) -> None:
    api = FakeAPI(
        clock=FakeClock(),
        create_error=ImageNotFound("no image"),
        remove_error=NotFound("no container"),
    )
    with pytest.raises(RunnerUnavailableError):
        sandbox_of(client=FakeDockerClient(api=api)).run(
            payload={},
            wall_clock=5,
        )
    assert "Could not remove" not in caplog.text


def test_leftovers_of_this_owner_are_removed() -> None:
    api = FakeAPI(clock=FakeClock())
    api.leftovers = [{"Id": "old-1"}, {"Id": "old-2"}]
    sandbox_of(client=FakeDockerClient(api=api)).remove_leftovers()
    assert api.listed == {
        "all": True,
        "filters": {"label": f"{OWNER_LABEL}={OWNER}"},
    }
    assert api.removed_names == ["old-1", "old-2"]


def test_cleanup_without_docker_only_logs(caplog: pytest.LogCaptureFixture) -> None:
    def factory() -> DockerClient:
        raise DockerException("down")

    DockerSandbox(
        client_factory=factory,
        owner=OWNER,
    ).remove_leftovers()
    assert "leftover" in caplog.text


def test_a_third_run_waits_and_is_then_busy() -> None:
    api = FakeAPI(clock=FakeClock())
    both_running = threading.Barrier(parties=3)
    release = threading.Event()
    original_wait = api.wait

    def wait(
        container: str,
        timeout: float,
    ) -> dict[str, int]:
        both_running.wait(timeout=5)
        release.wait(timeout=5)
        return original_wait(
            container=container,
            timeout=timeout,
        )

    api.wait = wait  # type: ignore[method-assign]
    sandbox = sandbox_of(
        client=FakeDockerClient(api=api),
        slot_wait=0.1,
    )

    def run() -> None:
        sandbox.run(
            payload={},
            wall_clock=5,
        )

    threads = [threading.Thread(target=run) for _ in range(2)]
    for thread in threads:
        thread.start()
    both_running.wait(timeout=5)
    with pytest.raises(RunnerBusyError):
        run()
    release.set()
    for thread in threads:
        thread.join(timeout=5)
    api.wait = original_wait  # type: ignore[method-assign]
    run()


def test_a_failed_run_frees_its_slot() -> None:
    api = FakeAPI(
        clock=FakeClock(),
        create_error=DockerException("gone"),
    )
    sandbox = sandbox_of(
        client=FakeDockerClient(api=api),
        slot_wait=0.1,
    )
    for _ in range(3):
        with pytest.raises(RunnerUnavailableError):
            sandbox.run(
                payload={},
                wall_clock=5,
            )


def test_status_answers_while_a_run_is_in_progress() -> None:
    api = FakeAPI(
        clock=FakeClock(),
        logs=result_line(index=0),
    )
    sandbox = sandbox_of(client=FakeDockerClient(api=api))
    original_wait = api.wait
    answered: list[bool] = []

    def wait(
        container: str,
        timeout: float,
    ) -> dict[str, int]:
        checker = threading.Thread(
            target=lambda: answered.append(sandbox.status().available),
            daemon=True,
        )
        checker.start()
        checker.join(timeout=2)
        assert answered == [True]
        return original_wait(
            container=container,
            timeout=timeout,
        )

    api.wait = wait  # type: ignore[method-assign]
    sandbox.run(
        payload={},
        wall_clock=5,
    )
