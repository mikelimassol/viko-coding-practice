"""Write an exercise's case files."""

import json
from pathlib import Path

from authoring.models import Args


def write_cases(
    path: Path,
    cases: list[Args],
    values: list[object],
) -> None:
    """Write value cases as a JSON array with one case per line.

    Args:
        path: The file to write.
        cases: The arguments of each case.
        values: The expected value of each case.
    """
    lines = [
        json.dumps(
            obj={"args": args, "expected": value},
            ensure_ascii=False,
        )
        for args, value in zip(cases, values, strict=True)
    ]
    path.write_text(
        data="[\n" + ",\n".join(f"  {line}" for line in lines) + "\n]\n",
        encoding="utf-8",
    )
