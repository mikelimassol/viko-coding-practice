"""What surrounds the runner container: limits, cleanup and the compose services."""

import json
import os
import subprocess
import threading
import time
from pathlib import Path
from uuid import uuid4

import pytest

from authoring.docker_host import docker_client
from exceptions import RunnerBusyError
from runner_service.container import (
    CONTAINER_KEYS,
    OWNER_LABEL,
    RUNNER_IMAGE,
    container_options,
)
from runner_service.docker_sandbox import DockerSandbox
from services.sandbox import build_payload
from services.syntax import COMPILE_SCRIPT
from tests.helpers import (
    REPO_ROOT,
    probe,
)


def test_docker_applies_the_settings(runner_image: None) -> None:
    api = docker_client().api
    options = container_options(owner="pytest-settings")
    host = {key: options[key] for key in options if key not in CONTAINER_KEYS}
    created = api.create_container(
        image=RUNNER_IMAGE,
        host_config=api.create_host_config(**host),
        **{key: options[key] for key in CONTAINER_KEYS},
    )
    try:
        config = api.inspect_container(container=created["Id"])
    finally:
        api.remove_container(container=created["Id"])
    applied = config["HostConfig"]
    assert applied["NetworkMode"] == "none"
    assert applied["CapDrop"] == ["ALL"]
    assert applied["SecurityOpt"] == ["no-new-privileges"]
    assert applied["ReadonlyRootfs"] is True and applied["Privileged"] is False
    assert applied["Memory"] == applied["MemorySwap"] == 256 * 1024 * 1024
    assert applied["NanoCpus"] == 1_000_000_000 and applied["PidsLimit"] == 64
    assert applied["LogConfig"] == {
        "Type": "json-file",
        "Config": {"max-size": "4m", "max-file": "1"},
    }
    assert {limit["Name"]: limit["Hard"] for limit in applied["Ulimits"]} == {
        "nofile": 64,
        "fsize": 1_048_576,
    }
    assert not applied["Binds"] and not config["Mounts"]


def test_third_run_waits_for_a_slot_and_keeps_its_full_time_limit(
    sandbox: DockerSandbox,
    tmp_path: Path,
) -> None:
    exercise, code = probe(
        tmp_path=tmp_path,
        body="    import time\n    time.sleep(0.8)\n    return 'ok'\n",
    )
    payload = build_payload(
        exercise=exercise,
        kind="run",
        code=code,
    )
    endings: list[tuple[str, int]] = []

    def run() -> None:
        output = sandbox.run(
            payload=payload,
            wall_clock=5,
        )
        endings.append((output.ended, len(output.results)))

    started = time.monotonic()
    threads = [threading.Thread(target=run) for _ in range(3)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=30)
    assert endings == [("exited", 2)] * 3
    # Each takes 1.6 s, and only two run at once.
    assert time.monotonic() - started > 3.2


def test_busy_after_the_wait(
    runner_image: None,
    tmp_path: Path,
) -> None:
    impatient = DockerSandbox(
        client_factory=docker_client,
        owner=f"pytest-{uuid4().hex}",
        slot_wait=0.2,
    )
    exercise, code = probe(
        tmp_path=tmp_path,
        body="    import time\n    time.sleep(0.9)\n    return 'ok'\n",
    )
    payload = build_payload(
        exercise=exercise,
        kind="run",
        code=code,
    )
    outcomes: list[str] = []

    def run() -> None:
        try:
            impatient.run(
                payload=payload,
                wall_clock=5,
            )
        except RunnerBusyError:
            outcomes.append("busy")
        else:
            outcomes.append("done")

    threads = [threading.Thread(target=run) for _ in range(3)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=30)
    assert sorted(outcomes) == ["busy", "done", "done"]


def test_cleanup_removes_only_its_own_containers(runner_image: None) -> None:
    client = docker_client()
    mine, other = (f"pytest-{uuid4().hex}" for _ in range(2))
    containers = {
        owner: client.containers.create(
            image=RUNNER_IMAGE,
            labels={OWNER_LABEL: owner},
        )
        for owner in (mine, other)
    }
    try:
        DockerSandbox(
            client_factory=docker_client,
            owner=mine,
        ).remove_leftovers()
        left = {
            owner
            for owner in (mine, other)
            if client.containers.list(
                all=True,
                filters={"label": f"{OWNER_LABEL}={owner}"},
            )
        }
        assert left == {other}
    finally:
        containers[other].remove(force=True)


@pytest.mark.parametrize(
    ("depth", "message"),
    [(5, None), (19, "MemoryError")],
    ids=["reasonable", "gigabytes"],
)
def test_syntax_check_memory_is_limited_on_linux(
    runner_image: None,
    depth: int,
    message: str | None,
) -> None:
    source = "".join(
        f"{' ' * level}try: pass\n{' ' * level}finally:\n" for level in range(depth)
    )
    source += " " * depth + "pass\n"
    wrapper = (
        "import io, sys\n"
        f"sys.stdin = io.TextIOWrapper(io.BytesIO({source.encode()!r}))\n"
    )
    script = COMPILE_SCRIPT.read_text(encoding="utf-8")
    container = docker_client().containers.run(
        image=RUNNER_IMAGE,
        entrypoint=["python", "-I", "-S", "-c"],
        command=[wrapper + script],
        mem_limit="1g",
        network_mode="none",
        detach=True,
    )
    try:
        exit_code = container.wait(timeout=30)["StatusCode"]
        logs = container.logs().decode()
    finally:
        container.remove(force=True)
    if message is None:
        assert (exit_code, json.loads(logs)) == (0, {"error": None})
    else:
        assert exit_code == 1
        assert message in logs


def test_only_the_runner_service_has_the_docker_socket() -> None:
    done = subprocess.run(
        [
            "docker",
            "compose",
            "--project-name",
            "pytest-config",
            "--project-directory",
            str(REPO_ROOT),
            "--env-file",
            "/dev/null",
            "config",
            "--format",
            "json",
        ],
        capture_output=True,
        check=True,
        env={
            **_path(),
            "POSTGRES_USER": "u",
            "POSTGRES_PASSWORD": "p",
            "POSTGRES_DB": "d",
        },
    )
    config = json.loads(done.stdout)
    services = config["services"]
    assert [
        name
        for name, service in services.items()
        if "docker.sock" in json.dumps(service.get("volumes", []))
    ] == ["runner"]
    runner = services["runner"]
    assert "ports" not in runner
    assert list(runner["networks"]) == ["runner"]
    assert config["networks"]["runner"]["internal"] is True
    assert runner["cap_drop"] == ["ALL"] and runner["read_only"] is True
    assert runner["environment"] == {"RUNNER_OWNER": "pytest-config"}
    assert "DOCKER_HOST" not in services["app"]["environment"]
    assert services["app"]["ports"][0]["host_ip"] == "127.0.0.1"


def _path() -> dict[str, str]:
    """The variables the docker command needs."""
    return {key: os.environ[key] for key in ("PATH", "HOME") if key in os.environ}
