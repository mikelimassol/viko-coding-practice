"""Cases are split so that no container reaches the wall clock cap."""

from typing import Any

from authoring.runs import run_cases
from services.models import SandboxOutput
from services.sandbox import WALL_CLOCK_CAP_SECONDS
from tests.helpers import (
    FakeSandbox,
    ok_result,
)


class _Echo(FakeSandbox):
    """Answers every case with its argument, and records the batches."""

    def __init__(self) -> None:
        super().__init__()
        self.batches: list[int] = []
        self.wall_clocks: list[float] = []

    def run(
        self,
        payload: dict[str, Any],
        wall_clock: float,
    ) -> SandboxOutput:
        self.batches.append(len(payload["cases"]))
        self.wall_clocks.append(wall_clock)
        return SandboxOutput(
            results=[
                ok_result(
                    index=case["index"],
                    value=case["args"]["value"],
                )
                for case in payload["cases"]
            ],
            ended="exited",
        )


def test_batches_fit_the_wall_clock_and_keep_the_order() -> None:
    sandbox = _Echo()
    results = run_cases(
        sandbox=sandbox,
        name="solution.py",
        code="",
        function="echo",
        cases=[{"value": number} for number in range(30)],
        time_limit_ms=2000,
    )
    assert [result.value for result in results] == list(range(30))
    assert sandbox.batches == [13, 13, 4]
    assert max(sandbox.wall_clocks) <= WALL_CLOCK_CAP_SECONDS
