"""Read which exercises are interview favourites."""

from collections.abc import Collection
from pathlib import Path

from pydantic import (
    TypeAdapter,
    ValidationError,
)

from exceptions import CatalogError

FILE_NAME = "favourites.json"

_SLUGS: TypeAdapter[list[str]] = TypeAdapter(list[str])


def read_favourites(
    root: Path,
    slugs: Collection[str],
) -> frozenset[str]:
    """Read and check ``favourites.json``, a list of slugs.

    It is a file of its own, because importing Exercism's exercises again replaces
    their ``exercise.json``.

    Args:
        root: The exercises directory.
        slugs: Every exercise there is.

    Returns:
        The favourites, or none if there is no such file.

    Raises:
        CatalogError: If the file is invalid, or names an exercise twice or one that
            does not exist.
    """
    path = root / FILE_NAME
    if not path.exists():
        return frozenset()
    try:
        favourites = _SLUGS.validate_json(path.read_bytes())
    except OSError as error:
        raise CatalogError(f"{path}: cannot read: {error}") from error
    except ValidationError as error:
        first = error.errors()[0]
        # Where in the list it is, unless the file as a whole is wrong.
        place = "".join(f"item {index}: " for index in first["loc"])
        raise CatalogError(f"{path}: {place}{first['msg']}") from error
    unknown = sorted(set(favourites) - set(slugs))
    if unknown:
        raise CatalogError(f"{path}: no such exercise: {', '.join(unknown)}")
    repeated = sorted({slug for slug in favourites if favourites.count(slug) > 1})
    if repeated:
        raise CatalogError(f"{path}: listed more than once: {', '.join(repeated)}")
    return frozenset(favourites)
