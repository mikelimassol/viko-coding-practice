"""The runner container's settings."""

from runner_service.container import (
    OWNER_LABEL,
    container_options,
)

OWNER = "tests"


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
