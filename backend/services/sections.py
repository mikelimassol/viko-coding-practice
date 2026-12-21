"""Check Markdown files that must have a fixed list of sections."""

import re
from collections.abc import Sequence
from pathlib import Path

from exceptions import CatalogError

_HEADING = re.compile(
    pattern=r"^## (.+)$",
    flags=re.MULTILINE,
)


def read_sections(
    path: Path,
    sections: Sequence[str],
) -> str:
    """Read a Markdown file and check its ``##`` sections.

    Args:
        path: The file.
        sections: The headings it must have, in this order.

    Returns:
        The file's text.

    Raises:
        CatalogError: If the file cannot be read, its headings are not ``sections``,
            or a section is empty.
    """
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as error:
        raise CatalogError(f"{path}: cannot read: {error}") from error
    # The text before the first heading, then each heading followed by its text.
    before, *parts = _HEADING.split(string=text)
    if before.strip() or parts[::2] != list(sections):
        raise CatalogError(
            f"{path}: the sections must be: {', '.join(sections)}; "
            f"found: {', '.join(parts[::2]) or 'none'}"
        )
    for title, body in zip(parts[::2], parts[1::2], strict=True):
        if not body.strip():
            raise CatalogError(f"{path}: {title}: is empty")
    return text
