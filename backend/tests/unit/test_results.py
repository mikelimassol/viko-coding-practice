"""Reading the container's result lines."""

import json

import pytest

from runner_service.results import parse_results


def line(
    stdout: str = "",
    duration_ms: int = 1,
) -> bytes:
    """Build one result line, with its text unescaped as the supervisor sends it."""
    result = {
        "index": 0,
        "status": "ok",
        "stdout": stdout,
        "durationMs": duration_ms,
    }
    return (json.dumps(result, ensure_ascii=False) + "\n").encode()


def test_blank_output_has_no_results() -> None:
    assert parse_results(raw=b"") == []


def test_unicode_line_separators_do_not_split_a_result() -> None:
    results = parse_results(raw=line(stdout="a\u2028b\u0085c"))
    assert results is not None
    assert [result.stdout for result in results] == ["a\u2028b\u0085c"]


@pytest.mark.parametrize(
    "duration_ms",
    [-1, 10**30],
)
def test_an_impossible_duration_is_malformed(duration_ms: int) -> None:
    assert parse_results(raw=line(duration_ms=duration_ms)) is None
