"""What the API sends for a class-based exercise."""

from pathlib import Path
from typing import Any

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from services.models import (
    HarnessResult,
    SandboxOutput,
)
from tests.api.test_exercises import (
    HIDDEN_KEYS,
    no_database,
)
from tests.helpers import (
    HIDDEN_SENTINEL,
    FakeSandbox,
    write_exercise,
)

__all__ = ["no_database"]

SAMPLE = {
    "script": [
        {"run": "x = echo(1)"},
        {"run": "x", "expected": 1},
        {"run": "echo(None)", "expected": None},
    ]
}
HIDDEN = {"script": [{"run": "echo('h')", "expected": HIDDEN_SENTINEL}]}


@pytest.fixture
def exercises_dir(tmp_path: Path) -> Path:
    """Write a catalog whose ``echo`` exercise has only script cases."""
    root = tmp_path / "exercises"
    root.mkdir()
    write_exercise(
        root=root,
        samples=[SAMPLE] * 2,
        hidden=[HIDDEN] * 3,
    )
    return root


def result(
    index: int,
    values: list[Any],
) -> HarnessResult:
    """Build the result of a script whose steps returned the values."""
    return HarnessResult.model_validate(
        {
            "index": index,
            "status": "ok",
            "steps": [{"status": "ok", "value": value} for value in values],
            "duration_ms": 1,
        }
    )


def test_detail_tells_an_unchecked_step_from_an_expected_none(
    client: TestClient,
    signed_in: None,
    no_database: None,  # noqa: F811
) -> None:
    response = client.get(url="/api/exercises/echo")
    assert response.status_code == 200
    assert response.json()["samples"] == [SAMPLE] * 2
    assert HIDDEN_SENTINEL not in response.text


def test_submit_reports_sample_steps_and_only_counts_for_hidden_ones(
    app: FastAPI,
    client: TestClient,
    signed_in: None,
    no_database: None,  # noqa: F811
) -> None:
    samples = [result(index=index, values=[None, 1, None]) for index in range(2)]
    hidden = [result(index=index, values=["private"]) for index in range(2, 5)]
    app.state.sandbox = FakeSandbox(
        outputs=[
            SandboxOutput(
                results=samples + hidden,
                ended="exited",
            )
        ]
    )
    response = client.post(
        url="/api/exercises/echo/submit",
        json={"code": "def echo(value): return value"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["verdict"] == "wrong_answer"
    steps = body["sampleResults"][0]["steps"]
    assert [step["status"] for step in steps] == ["passed"] * 3
    assert "expected" not in steps[0]
    assert steps[2]["expected"] is None
    assert set(body["hiddenSummary"]) == HIDDEN_KEYS
    assert body["hiddenSummary"]["failed"] == 3
    assert HIDDEN_SENTINEL not in response.text
    assert "private" not in response.text
