"""Read the drawn dry runs of an exercise's sample cases."""

from pathlib import Path

from pydantic import (
    TypeAdapter,
    ValidationError,
)

from exceptions import CatalogError
from services.field_error import field_error
from services.models import DryRun

FILE_NAME = "dry_run.json"
_DRY_RUNS: TypeAdapter[list[DryRun]] = TypeAdapter(list[DryRun])


def read_dry_runs(
    folder: Path,
    samples: int,
) -> list[DryRun]:
    """Read and check ``dry_run.json``.

    Args:
        folder: The exercise folder.
        samples: How many sample cases the exercise has.

    Returns:
        One dry run per sample, or none if the exercise has no file yet.

    Raises:
        CatalogError: If the file cannot be read or is invalid, or does not have one
            dry run for each sample.
    """
    path = folder / FILE_NAME
    if not path.exists():
        return []
    try:
        dry_runs = _DRY_RUNS.validate_json(path.read_bytes())
    except OSError as error:
        raise CatalogError(f"{path}: cannot read: {error}") from error
    except ValidationError as error:
        raise CatalogError(f"{path}: {field_error(error=error)}") from error
    if len(dry_runs) != samples:
        raise CatalogError(
            f"{path}: need one dry run per sample, {samples}, got {len(dry_runs)}"
        )
    return dry_runs
