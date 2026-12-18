"""The sandbox service, against a fake Docker client."""

import json
from collections.abc import Iterator
from pathlib import Path
from typing import (
    Any,
    cast,
)

import pytest
import requests
from docker import DockerClient
from docker.errors import (
    DockerException,
    ImageNotFound,
)

from exceptions import RunnerUnavailableError
from services.catalog import load_catalog
from services.models import Exercise
from services.sandbox import (
    MAX_RESULT_BYTES,
    RUNNER_IMAGE,
    RUNNER_LABEL,
    DockerSandbox,
    build_payload,
    container_options,
    parse_results,
    wall_clock_seconds,
)
from tests.helpers import (
    HIDDEN_SENTINEL,
    FakeClock,
    write_exercise,
)


class FakeSocket:
    """The raw socket behind an attach: records what was sent."""

    def __init__(self) -> None:
        self.sent = b""
        self.shut_down = False
        self.closed = False

    def sendall(self, data: bytes) -> None:
        self.sent += data

    def shutdown(self, how: int) -> None:
        self.shut_down = True

    def close(self) -> None:
        self.closed = True


class FakeAttach:
    """What ``attach_socket`` returns: a wrapper around the raw socket."""

    def __init__(self) -> None:
        self._sock = FakeSocket()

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
        oom: bool = False,
    ) -> None:
        self.clock = clock
        self.logs_data = logs
        self.wait_error = wait_error
        self.logs_error = logs_error
        self.create_error = create_error
        self.oom = oom
        self.host_config: dict[str, Any] = {}
        self.container_config: dict[str, Any] = {}
        self.attach = FakeAttach()
        self.started_at: float | None = None
        self.attached_before_start = False
        self.wait_timeout: float | None = None
        self.killed = False
        self.removed = False

    def create_host_config(self, **kwargs: Any) -> dict[str, Any]:
        self.host_config = kwargs
        return {"host": kwargs}

    def create_container(self, **kwargs: Any) -> dict[str, str]:
        if self.create_error is not None:
            raise self.create_error
        self.container_config = kwargs
        return {"Id": "c1"}

    def attach_socket(self, container: str, params: dict[str, int]) -> FakeAttach:
        self.attached_before_start = self.started_at is None
        return self.attach

    def start(self, container: str) -> None:
        self.started_at = self.clock()

    def wait(self, container: str, timeout: float) -> dict[str, int]:
        self.wait_timeout = timeout
        if self.wait_error is not None:
            raise self.wait_error
        return {"StatusCode": 0}

    def kill(self, container: str) -> None:
        self.killed = True

    def inspect_container(self, container: str) -> dict[str, Any]:
        return {"State": {"OOMKilled": self.oom}}

    def logs(self, container: str, **kwargs: Any) -> Iterator[bytes]:
        if self.logs_error is not None:
            raise self.logs_error
        for start in range(0, len(self.logs_data), 64 * 1024):
            yield self.logs_data[start : start + 64 * 1024]

    def remove_container(self, container: str, force: bool) -> None:
        self.removed = force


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

    def __init__(self, api: FakeAPI, image_present: bool = True) -> None:
        self.api = api
        self.images = FakeImages(present=image_present)
        self.pings = 0

    def ping(self) -> bool:
        self.pings += 1
        return True


def exercise_of(tmp_path: Path, **overrides: Any) -> Exercise:
    write_exercise(root=tmp_path, **overrides)
    return load_catalog(root=tmp_path).get(slug="echo")


def sandbox_of(
    client: FakeDockerClient,
    clock: FakeClock | None = None,
) -> DockerSandbox:
    return DockerSandbox(
        client_factory=lambda: cast(DockerClient, client),
        clock=clock or client.api.clock,
    )


def result_line(index: int, value: Any = 1) -> bytes:
    line = {"index": index, "status": "ok", "value": value, "durationMs": 1}
    return (json.dumps(line) + "\n").encode()


def test_container_options_apply_every_setting() -> None:
    options = container_options()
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
    assert options["labels"] == {RUNNER_LABEL: "1"}
    assert options["stdin_open"] is True and options["tty"] is False
    assert "volumes" not in options and "mounts" not in options
    assert "binds" not in options


def test_run_passes_every_setting_to_docker() -> None:
    api = FakeAPI(clock=FakeClock(), logs=result_line(index=0))
    sandbox_of(client=FakeDockerClient(api=api)).run(
        payload={"cases": [{"index": 0}]},
        wall_clock=5,
    )
    assert {**api.host_config, **api.container_config} == {
        **container_options(),
        "image": RUNNER_IMAGE,
        "host_config": {"host": api.host_config},
    }


def test_payload_has_no_expected_outputs(tmp_path: Path) -> None:
    exercise = exercise_of(
        tmp_path=tmp_path,
        hidden=[
            {"args": {"value": 1}, "expected": HIDDEN_SENTINEL},
            {"args": {"value": 2}, "error": {"type": HIDDEN_SENTINEL, "message": "m"}},
            {"args": {"value": HIDDEN_SENTINEL}, "expected": 3},
        ],
    )
    payload = build_payload(exercise=exercise, kind="submit", code="x = 1")
    text = json.dumps(payload)
    assert text.count(HIDDEN_SENTINEL) == 1
    assert '"expected"' not in text and '"error"' not in text
    assert payload["cases"][4] == {
        "index": 4,
        "function": "echo",
        "args": {"value": HIDDEN_SENTINEL},
    }
    assert payload["code"] == "x = 1" and payload["timeLimitMs"] == 1000
    assert payload["support"] == []


def test_run_payload_has_samples_only(tmp_path: Path) -> None:
    exercise = exercise_of(tmp_path=tmp_path)
    payload = build_payload(exercise=exercise, kind="run", code="")
    assert [case["index"] for case in payload["cases"]] == [0, 1]
    assert HIDDEN_SENTINEL not in json.dumps(payload)


def test_wall_clock_is_capped_at_30_seconds(tmp_path: Path) -> None:
    many = exercise_of(
        tmp_path=tmp_path / "many",
        timeLimitMs=2000,
        hidden=[{"args": {"value": n}, "expected": n} for n in range(18)],
    )
    assert wall_clock_seconds(exercise=many, kind="submit") == 30
    few = exercise_of(tmp_path=tmp_path / "few", timeLimitMs=2000)
    assert wall_clock_seconds(exercise=few, kind="run") == 7


def test_run_removes_the_container_on_success() -> None:
    api = FakeAPI(clock=FakeClock(), logs=result_line(index=0) + result_line(index=1))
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
    sandbox_of(client=FakeDockerClient(api=api)).run(payload={}, wall_clock=5)
    assert api.wait_timeout == 3


def test_run_removes_the_container_when_reading_fails() -> None:
    api = FakeAPI(clock=FakeClock(), logs_error=RuntimeError("socket closed"))
    with pytest.raises(RuntimeError):
        sandbox_of(client=FakeDockerClient(api=api)).run(payload={}, wall_clock=5)
    assert api.removed


def test_docker_error_before_start_is_runner_unavailable() -> None:
    api = FakeAPI(clock=FakeClock(), create_error=DockerException("gone"))
    with pytest.raises(RunnerUnavailableError) as raised:
        sandbox_of(client=FakeDockerClient(api=api)).run(payload={}, wall_clock=5)
    assert raised.value.reason == "Docker is not reachable"
    assert api.started_at is None


def test_missing_image_on_create_is_runner_unavailable() -> None:
    api = FakeAPI(clock=FakeClock(), create_error=ImageNotFound("no image"))
    with pytest.raises(RunnerUnavailableError) as raised:
        sandbox_of(client=FakeDockerClient(api=api)).run(payload={}, wall_clock=5)
    assert raised.value.reason == (
        "the runner image coding-practice-runner:latest is missing"
    )


def test_unreachable_client_on_run_is_runner_unavailable() -> None:
    def factory() -> DockerClient:
        raise DockerException("Error while fetching server API version")

    sandbox = DockerSandbox(client_factory=factory, clock=FakeClock())
    with pytest.raises(RunnerUnavailableError):
        sandbox.run(payload={}, wall_clock=5)


def test_wait_timeout_kills_and_reports_wall_clock() -> None:
    api = FakeAPI(
        clock=FakeClock(),
        logs=result_line(index=0) + b'{"index": 1, "sta',
        wait_error=requests.exceptions.ReadTimeout(),
    )
    output = sandbox_of(client=FakeDockerClient(api=api)).run(payload={}, wall_clock=5)
    assert output.ended == "wall_clock"
    assert [result.index for result in output.results] == [0]
    assert api.killed and api.removed


def test_oom_killed_reports_oom() -> None:
    api = FakeAPI(clock=FakeClock(), logs=result_line(index=0), oom=True)
    output = sandbox_of(client=FakeDockerClient(api=api)).run(payload={}, wall_clock=5)
    assert output.ended == "oom"
    assert [result.index for result in output.results] == [0]
    assert api.removed


@pytest.mark.parametrize(
    "logs",
    [
        result_line(index=0, value="x" * MAX_RESULT_BYTES),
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
    api = FakeAPI(clock=FakeClock(), logs=logs)
    output = sandbox_of(client=FakeDockerClient(api=api)).run(payload={}, wall_clock=5)
    assert output.ended == "malformed"
    assert output.results == []
    assert api.removed


def test_parse_results_accepts_blank_output() -> None:
    assert parse_results(raw=b"") == []


def test_status_caches_for_ten_seconds() -> None:
    clock = FakeClock()
    client = FakeDockerClient(api=FakeAPI(clock=clock))
    sandbox = sandbox_of(client=client, clock=clock)
    assert sandbox.status().available
    clock.now += 9
    assert sandbox.status().available
    assert client.pings == 1
    clock.now += 2
    sandbox.status()
    assert client.pings == 2


def test_status_reports_missing_image() -> None:
    client = FakeDockerClient(api=FakeAPI(clock=FakeClock()), image_present=False)
    status = sandbox_of(client=client).status()
    assert not status.available
    assert status.reason == "the runner image coding-practice-runner:latest is missing"


def test_status_reports_docker_unreachable() -> None:
    def factory() -> DockerClient:
        raise DockerException("Error while fetching server API version")

    status = DockerSandbox(client_factory=factory, clock=FakeClock()).status()
    assert not status.available
    assert status.reason == "Docker is not reachable"
