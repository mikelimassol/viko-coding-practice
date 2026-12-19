"""Which tests of an imported exercise are its visible samples.

Exercism starts with its simplest tests, so the first two often reach only one function. The
samples here call every function that the starter leaves empty, so Run notices a missing one. ``tests/sandbox/test_required_functions.py`` checks that.
"""

from __future__ import annotations

from typing import Any

DEFAULT = [0, 1]

# Positions among the tests that expect a value, in Exercism's order.
SAMPLES: dict[str, list[int]] = {
    "affine-cipher": [0, 1, 8],
    "allergies": [0, 1, 44],
    "atbash-cipher": [0, 1, 8],
    "bank-account": [1, 3, 6],
    "binary-search-tree": [1, 3, 9],
    "circular-buffer": [2, 5, 8],
    "clock": [0, 6, 23, 34, 42],
    "custom-set": [1, 3, 10, 14, 24, 30, 34, 39],
    "go-counting": [0, 1, 5],
    "grade-school": [5, 8, 19],
    "high-scores": [1, 2, 3],
    "linked-list": [0, 1, 4, 12],
    "matrix": [1, 5],
    "phone-number": [0, 1, 6],
    "pov": [1, 7],
    "rail-fence-cipher": [0, 1, 4],
    "robot-simulator": [0, 2, 10, 14],
    "run-length-encoding": [1, 2, 8],
    "scale-generator": [0, 1, 2],
    "simple-linked-list": [3, 6, 7, 11, 14, 17],
    "variable-length-quantity": [1, 5, 24],
    "zipper": [1, 8, 9, 10],
}


def split_cases(
    slug: str,
    cases: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Return (samples, hidden) for one exercise. Only a test that expects a value can be a sample."""
    with_value = [
        case for case in cases if "expected" in case or any("expected" in step for step in case.get("script", []))
    ]
    positions = SAMPLES.get(slug, DEFAULT)
    if len(with_value) <= max(positions):
        raise SystemExit(f"{slug}: too few tests that expect a value ({len(with_value)})")
    samples = [with_value[position] for position in positions]
    return samples, [case for case in cases if not any(case is sample for sample in samples)]
