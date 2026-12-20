"""Read the written explanation of an exercise's solution."""

import re
from pathlib import Path

from exceptions import CatalogError

FILE_NAME = "explanation.md"
# Every explanation has these sections, in this order.
SECTIONS = [
    "Idea",
    "How the code works",
    "Why it is correct",
    "Complexity",
    "Edge cases and easy mistakes",
    "Other approaches",
]

_HEADING = re.compile(
    pattern=r"^## (.+)$",
    flags=re.MULTILINE,
)


def read_explanation(folder: Path) -> str | None:
    """Read and check ``explanation.md``.

    Args:
        folder: The exercise folder.

    Returns:
        The explanation in Markdown, or None if there is no such file.

    Raises:
        CatalogError: If the file cannot be read, its sections are not those of
            ``SECTIONS``, or one of them is empty.
    """
    path = folder / FILE_NAME
    if not path.exists():
        return None
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as error:
        raise CatalogError(f"{path}: cannot read: {error}") from error
    # The text before the first heading, then each heading followed by its text.
    before, *parts = _HEADING.split(string=text)
    if before.strip() or parts[::2] != SECTIONS:
        raise CatalogError(
            f"{path}: the sections must be: {', '.join(SECTIONS)}; "
            f"found: {', '.join(parts[::2]) or 'none'}"
        )
    for title, body in zip(parts[::2], parts[1::2], strict=True):
        if not body.strip():
            raise CatalogError(f"{path}: {title}: is empty")
    return text
