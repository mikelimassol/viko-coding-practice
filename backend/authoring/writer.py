"""Write an exercise's case files."""

import json
from pathlib import Path
from typing import Any

from authoring.answers import case_data
from authoring.models import CaseInput


def write_cases(
    path: Path,
    cases: list[CaseInput],
    values: list[Any],
) -> None:
    """Write cases as a JSON array with one case per line.

    Args:
        path: The file to write.
        cases: The inputs.
        values: The solution's answer for each case.
    """
    lines = [
        json.dumps(
            obj=case_data(
                case=case,
                answer=value,
            ),
            ensure_ascii=False,
        )
        for case, value in zip(cases, values, strict=True)
    ]
    path.write_text(
        data="[\n" + ",\n".join(f"  {line}" for line in lines) + "\n]\n",
        encoding="utf-8",
    )
