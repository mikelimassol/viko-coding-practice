"""Create the folder of a new original exercise."""

import ast
import json
import re
import textwrap
from collections.abc import Sequence
from pathlib import Path
from typing import get_args

from authoring import templates
from authoring.exceptions import AuthoringError
from exceptions import CatalogError
from services.models import (
    Pattern,
    SupportName,
)
from services.support import (
    NODE_NAMES,
    read_support,
)

PATTERNS: tuple[str, ...] = get_args(Pattern)
SUPPORT: tuple[SupportName, ...] = get_args(SupportName)


def class_comment(
    name: SupportName,
    source: str,
) -> str:
    """Write a support module's class as the comment that a starter shows.

    Args:
        name: The module.
        source: Its source.

    Returns:
        The class definition, commented out.
    """
    (node,) = [
        node
        for node in ast.parse(source=source).body
        if isinstance(node, ast.ClassDef) and node.name == NODE_NAMES[name]
    ]
    text = ast.get_source_segment(
        source=source,
        node=node,
    )
    assert text is not None
    return textwrap.indent(
        text=text,
        prefix="# ",
    )


def _metadata(
    slug: str,
    pattern: str,
    is_class: bool,
    support: Sequence[SupportName],
) -> dict[str, object]:
    """Fill in what is known of ``exercise.json``.

    Args:
        slug: The exercise's slug.
        pattern: Its pattern.
        is_class: Whether the user writes a class instead of a function.
        support: The support modules it uses.

    Returns:
        The file's contents.
    """
    entrypoint = slug.replace("-", "_")
    if is_class:
        entrypoint = slug.title().replace("-", "")
    return {
        "slug": slug,
        "title": slug.replace("-", " ").title(),
        "difficulty": "medium",
        "topics": [],
        "pattern": pattern,
        "entrypoint": entrypoint,
        "exports": [entrypoint],
        "support": list(support),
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
    is_class: bool = False,
    support: Sequence[SupportName] = (),
) -> Path:
    """Create an exercise folder with templates to fill in.

    Args:
        root: The exercises directory.
        slug: The new exercise's slug.
        pattern: One of the pattern categories.
        is_class: Whether the user writes a class, tested by scripts.
        support: The support modules it uses.

    Returns:
        The new folder.

    Raises:
        AuthoringError: If the slug or pattern is invalid, the folder exists, or a
            support module cannot be read.
    """
    if re.fullmatch(r"[a-z][a-z0-9]*(-[a-z0-9]+)*", slug) is None:
        raise AuthoringError(f"{slug!r} is not a slug like 'top-k-tags'")
    if pattern not in PATTERNS:
        raise AuthoringError(f"{pattern!r} is not one of: {', '.join(PATTERNS)}")
    support = list(dict.fromkeys(support))
    folder = root / slug
    if folder.exists():
        raise AuthoringError(f"{folder} already exists")
    try:
        sources = read_support(
            root=root,
            names=support,
        )
    except CatalogError as error:
        raise AuthoringError(str(error)) from error
    comments = "".join(
        class_comment(
            name=name,
            source=sources[name],
        )
        + "\n\n\n"
        for name in support
    )
    metadata = _metadata(
        slug=slug,
        pattern=pattern,
        is_class=is_class,
        support=support,
    )
    files = {
        "exercise.json": json.dumps(
            obj=metadata,
            indent=2,
        )
        + "\n",
        "prompt.md": templates.PROMPT,
        "starter.py": comments
        + (templates.CLASS_STARTER if is_class else templates.STARTER),
        "solution.py": templates.CLASS_SOLUTION if is_class else templates.SOLUTION,
        "explanation.md": templates.EXPLANATION,
        "_authoring/brute.py": (templates.CLASS_BRUTE if is_class else templates.BRUTE),
        "_authoring/generate.py": (
            templates.CLASS_GENERATE if is_class else templates.GENERATE
        ),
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
