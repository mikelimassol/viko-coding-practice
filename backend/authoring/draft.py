"""Read what the author wrote, before anything runs."""

from pathlib import Path

from pydantic import ValidationError

from authoring.exceptions import AuthoringError
from authoring.models import Draft
from authoring.problems import first_problem
from exceptions import CatalogError
from services.models import ExerciseMeta
from services.support import read_support
from services.syntax import check_syntax


def _read(path: Path) -> str:
    """Read one of the author's files.

    Args:
        path: The file.

    Returns:
        Its contents.

    Raises:
        AuthoringError: If it cannot be read.
    """
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as error:
        raise AuthoringError(f"cannot read {path}: {error}") from error


def _read_code(path: Path) -> str:
    """Read a Python file and check its syntax.

    Args:
        path: The file.

    Returns:
        Its source.

    Raises:
        AuthoringError: If it cannot be read or does not compile.
    """
    code = _read(path=path)
    error = check_syntax(code=code)
    if error is not None:
        raise AuthoringError(f"{path}: line {error.line}: {error.message}")
    return code


def read_draft(folder: Path) -> Draft:
    """Read an exercise folder whose case files may not exist yet.

    Args:
        folder: The exercise folder.

    Returns:
        The author's files.

    Raises:
        AuthoringError: If a file is missing or invalid.
    """
    meta_path = folder / "exercise.json"
    try:
        meta = ExerciseMeta.model_validate_json(json_data=_read(path=meta_path))
    except ValidationError as error:
        raise AuthoringError(f"{meta_path}: {first_problem(error=error)}") from error
    try:
        support = read_support(
            root=folder.parent,
            names=meta.support,
        )
    except CatalogError as error:
        raise AuthoringError(str(error)) from error
    return Draft(
        meta=meta,
        solution=_read_code(path=folder / "solution.py"),
        brute=_read_code(path=folder / "_authoring" / "brute.py"),
        generate=_read_code(path=folder / "_authoring" / "generate.py"),
        support=support,
    )
