"""Create the folder of a new original exercise."""

import json
import re
from pathlib import Path
from typing import get_args

from authoring import templates
from authoring.exceptions import AuthoringError
from services.models import Pattern

PATTERNS: tuple[str, ...] = get_args(Pattern)


def _metadata(
    slug: str,
    pattern: str,
) -> dict[str, object]:
    """Fill in what is known of ``exercise.json``.

    Args:
        slug: The exercise's slug.
        pattern: Its pattern.

    Returns:
        The file's contents.
    """
    entrypoint = slug.replace("-", "_")
    return {
        "slug": slug,
        "title": slug.replace("-", " ").title(),
        "difficulty": "medium",
        "topics": [],
        "pattern": pattern,
        "entrypoint": entrypoint,
        "exports": [entrypoint],
        "constraints": [],
        "examples": [],
        "compare": "exact",
        "timeLimitMs": 2000,
        # Originals sort by pattern, ahead of the imported exercises (100 and up).
        "order": PATTERNS.index(pattern) + 1,
        "source": None,
    }


def scaffold(
    root: Path,
    slug: str,
    pattern: str,
) -> Path:
    """Create an exercise folder with templates to fill in.

    Args:
        root: The exercises directory.
        slug: The new exercise's slug.
        pattern: One of the pattern categories.

    Returns:
        The new folder.

    Raises:
        AuthoringError: If the slug or pattern is invalid, or the folder exists.
    """
    if re.fullmatch(r"[a-z][a-z0-9]*(-[a-z0-9]+)*", slug) is None:
        raise AuthoringError(f"{slug!r} is not a slug like 'top-k-tags'")
    if pattern not in PATTERNS:
        raise AuthoringError(f"{pattern!r} is not one of: {', '.join(PATTERNS)}")
    folder = root / slug
    if folder.exists():
        raise AuthoringError(f"{folder} already exists")
    metadata = _metadata(
        slug=slug,
        pattern=pattern,
    )
    files = {
        "exercise.json": json.dumps(
            obj=metadata,
            indent=2,
        )
        + "\n",
        "prompt.md": templates.PROMPT,
        "starter.py": templates.STARTER,
        "solution.py": templates.SOLUTION,
        "_authoring/brute.py": templates.BRUTE,
        "_authoring/generate.py": templates.GENERATE,
    }
    (folder / "_authoring").mkdir(parents=True)
    for name, text in files.items():
        if name.endswith(".py"):
            text = text.format(entrypoint=metadata["entrypoint"])
        (folder / name).write_text(
            data=text,
            encoding="utf-8",
        )
    return folder
