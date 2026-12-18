"""Make text safe to store in PostgreSQL."""

from typing import Any

# PostgreSQL text and jsonb reject NUL, so it is stored as the replacement character.
NUL = "\0"
REPLACEMENT = "\ufffd"


def replace_nul(value: Any) -> Any:
    """Replace NUL characters in every string, dict keys included.

    Args:
        value: A JSON-style value.

    Returns:
        A copy with no NUL character in any string.
    """
    if isinstance(value, str):
        return value.replace(NUL, REPLACEMENT)
    if isinstance(value, dict):
        return {
            replace_nul(value=key): replace_nul(value=item)
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [replace_nul(value=item) for item in value]
    return value
