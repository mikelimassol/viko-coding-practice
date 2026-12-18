"""Read what a runner container wrote."""

from pydantic import ValidationError

from services.models import HarnessResult

MAX_RESULT_BYTES = 512 * 1024


def parse_results(raw: bytes) -> list[HarnessResult] | None:
    """Parse the container's result lines.

    Args:
        raw: The container's stdout.

    Returns:
        The results, or None when the output is oversized, not UTF-8, has a line
        that is not a valid result, or repeats an index.
    """
    if len(raw) > MAX_RESULT_BYTES:
        return None
    try:
        text = raw.decode(encoding="utf-8")
    except UnicodeDecodeError:
        return None
    results: list[HarnessResult] = []
    seen: set[int] = set()
    for line in text.split(sep="\n"):
        if not line.strip():
            continue
        try:
            result = HarnessResult.model_validate_json(json_data=line)
        except ValidationError:
            return None
        if result.index in seen:
            return None
        seen.add(result.index)
        results.append(result)
    return results
