"""Read the written explanation of an exercise's solution."""

from pathlib import Path

from services.sections import read_sections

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


def read_explanation(folder: Path) -> str:
    """Read and check ``explanation.md``.

    Args:
        folder: The exercise folder.

    Returns:
        The explanation in Markdown.

    Raises:
        CatalogError: If the file cannot be read, its sections are not those of
            ``SECTIONS``, or one of them is empty.
    """
    return read_sections(
        path=folder / FILE_NAME,
        sections=SECTIONS,
    )
