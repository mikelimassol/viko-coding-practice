"""Load and validate the exercise folders, and look exercises up."""

import ast
import json
from pathlib import Path
from typing import Any

from pydantic import (
    TypeAdapter,
    ValidationError,
)

from exceptions import (
    CatalogError,
    ExerciseNotFoundError,
)
from services.dry_run import read_dry_runs
from services.explanation import read_explanation
from services.favourites import read_favourites
from services.field_error import field_error
from services.models import (
    Case,
    Difficulty,
    Exercise,
    ExerciseMeta,
    Pattern,
    SampleCase,
    ScriptCase,
    ValueCase,
)
from services.script import check_script
from services.support import (
    NODE_NAMES,
    check_expected,
    check_value,
    read_support,
)

MIN_SAMPLES = 2
MIN_HIDDEN = 3
MIN_ORIGINAL_HIDDEN = 8

_SAMPLES: TypeAdapter[list[SampleCase]] = TypeAdapter(list[SampleCase])
_HIDDEN: TypeAdapter[list[Case]] = TypeAdapter(list[Case])


def defined_names(source: str) -> set[str]:
    """List the names a module defines at top level.

    Args:
        source: Python source.

    Returns:
        Names of top-level functions, classes and assignment targets.
    """
    names: set[str] = set()
    for node in ast.parse(source=source).body:
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef):
            names.add(node.name)
        elif isinstance(node, ast.Assign):
            for target in node.targets:
                names.update(
                    child.id
                    for child in ast.walk(node=target)
                    if isinstance(child, ast.Name)
                )
        elif isinstance(node, ast.AnnAssign | ast.AugAssign):
            names.update(
                child.id
                for child in ast.walk(node=node.target)
                if isinstance(child, ast.Name)
            )
    return names


class Catalog:
    """All exercises, sorted by ``order`` then slug."""

    def __init__(self, exercises: list[Exercise]) -> None:
        """Keep the exercises in library order.

        Args:
            exercises: The exercises to hold.
        """
        self._exercises = sorted(
            exercises,
            key=lambda exercise: (exercise.meta.order, exercise.meta.slug),
        )
        self._by_slug = {exercise.meta.slug: exercise for exercise in self._exercises}

    def all(self) -> list[Exercise]:
        """List every exercise.

        Returns:
            The exercises in library order.
        """
        return list(self._exercises)

    def get(self, slug: str) -> Exercise:
        """Find one exercise.

        Args:
            slug: The exercise's slug.

        Returns:
            The exercise.

        Raises:
            ExerciseNotFoundError: If no exercise has this slug.
        """
        try:
            return self._by_slug[slug]
        except KeyError:
            raise ExerciseNotFoundError(slug) from None

    def search(
        self,
        difficulty: Difficulty | None,
        topic: str | None,
        pattern: Pattern | None,
        q: str | None,
    ) -> list[Exercise]:
        """Filter the exercises; each filter given must match.

        Args:
            difficulty: Required difficulty, if any.
            topic: A topic the exercise must have, if any.
            pattern: Required pattern, if any.
            q: Case-insensitive substring of the title, if any.

        Returns:
            The matching exercises in library order.
        """
        needle = q.lower() if q else None
        return [
            exercise
            for exercise in self._exercises
            if (difficulty is None or exercise.meta.difficulty == difficulty)
            and (topic is None or topic in exercise.meta.topics)
            and (pattern is None or exercise.meta.pattern == pattern)
            and (needle is None or needle in exercise.meta.title.lower())
        ]


def _read(path: Path) -> str:
    """Read a text file.

    Args:
        path: The file.

    Returns:
        Its contents.

    Raises:
        CatalogError: If it cannot be read.
    """
    try:
        return path.read_text(encoding="utf-8")
    except OSError as error:
        raise CatalogError(f"{path}: cannot read: {error}") from error


def _read_json(path: Path) -> Any:
    """Read and parse a JSON file.

    Args:
        path: The file.

    Returns:
        The parsed value.

    Raises:
        CatalogError: If it cannot be read or parsed.
    """
    try:
        return json.loads(_read(path=path))
    except json.JSONDecodeError as error:
        raise CatalogError(f"{path}: invalid JSON: {error}") from error


def _names(
    path: Path,
    source: str,
) -> set[str]:
    """List the names a Python file defines.

    Args:
        path: The file, for error messages.
        source: Its source.

    Returns:
        Its top-level names.

    Raises:
        CatalogError: If it does not parse.
    """
    try:
        return defined_names(source=source)
    except SyntaxError as error:
        raise CatalogError(f"{path}: invalid Python: {error}") from error


def _check_case(
    case: Case,
    meta: ExerciseMeta,
) -> None:
    """Check that a case fits its exercise.

    Args:
        case: The case.
        meta: The exercise's metadata.

    Raises:
        ValueError: If the case uses a name, or a list or tree, that its exercise
            does not have.
    """
    if isinstance(case, ScriptCase):
        check_script(
            case=case,
            names=meta.exports + [NODE_NAMES[name] for name in meta.support],
        )
        expected = [step.expected for step in case.script]
    else:
        if case.function is not None and case.function not in meta.exports:
            raise ValueError(f"function {case.function!r} is not exported")
        check_value(
            value=list(case.args.values()),
            support=meta.support,
        )
        expected = [case.expected] if isinstance(case, ValueCase) else []
    for value in expected:
        check_expected(
            value=value,
            support=meta.support,
        )


def _load_exercise(
    folder: Path,
    favourite: bool,
    with_dry_runs: bool,
) -> Exercise:
    """Load and validate one exercise folder.

    Args:
        folder: The exercise folder.
        favourite: Whether it is an interview favourite.
        with_dry_runs: Whether to read its dry runs.

    Returns:
        The exercise.

    Raises:
        CatalogError: If any file is missing or invalid.
    """
    meta_path = folder / "exercise.json"
    try:
        meta = ExerciseMeta.model_validate(obj=_read_json(path=meta_path))
    except ValidationError as error:
        raise CatalogError(f"{meta_path}: {field_error(error=error)}") from error
    prompt = _read(path=folder / "prompt.md")
    starter = _read(path=folder / "starter.py")
    solution = _read(path=folder / "solution.py")
    samples_path = folder / "samples.json"
    hidden_path = folder / "hidden.json"
    try:
        samples = _SAMPLES.validate_python(_read_json(path=samples_path))
    except ValidationError as error:
        reason = field_error(error=error)
        raise CatalogError(f"{samples_path}: samples: {reason}") from error
    try:
        hidden = _HIDDEN.validate_python(_read_json(path=hidden_path))
    except ValidationError as error:
        reason = field_error(error=error)
        raise CatalogError(f"{hidden_path}: hidden: {reason}") from error

    if meta.slug != folder.name:
        raise CatalogError(f"{meta_path}: slug: {meta.slug!r} is not {folder.name!r}")
    if meta.entrypoint not in meta.exports:
        raise CatalogError(f"{meta_path}: entrypoint: not in exports")
    for file_name, source in (("starter.py", starter), ("solution.py", solution)):
        missing = set(meta.exports) - _names(
            path=folder / file_name,
            source=source,
        )
        if missing:
            raise CatalogError(
                f"{folder / file_name}: exports: {sorted(missing)} not defined"
            )
    if len(samples) < MIN_SAMPLES:
        raise CatalogError(
            f"{samples_path}: samples: need at least {MIN_SAMPLES}, got {len(samples)}"
        )
    min_hidden = MIN_HIDDEN if meta.source else MIN_ORIGINAL_HIDDEN
    if len(hidden) < min_hidden:
        raise CatalogError(
            f"{hidden_path}: hidden: need at least {min_hidden}, got {len(hidden)}"
        )
    for path, cases in ((samples_path, samples), (hidden_path, hidden)):
        for index, case in enumerate(cases):
            try:
                _check_case(
                    case=case,
                    meta=meta,
                )
            except ValueError as error:
                raise CatalogError(f"{path}: case {index}: {error}") from error
    return Exercise(
        meta=meta,
        prompt=prompt,
        starter=starter,
        solution=solution,
        explanation=read_explanation(folder=folder),
        dry_runs=read_dry_runs(
            folder=folder,
            samples=len(samples),
        )
        if with_dry_runs
        else [],
        samples=samples,
        hidden=hidden,
        support=read_support(
            root=folder.parent,
            names=meta.support,
        ),
        favourite=favourite,
    )


def load_catalog(
    root: Path,
    with_dry_runs: bool = True,
) -> Catalog:
    """Load every exercise folder under a directory.

    Folders whose names start with ``_`` or ``.`` are not exercises.

    Args:
        root: The exercises directory.
        with_dry_runs: Whether to read the dry runs. The tool that rebuilds them does
            not, because they may no longer fit the samples.

    Returns:
        The catalog.

    Raises:
        CatalogError: If any exercise, or the list of favourites, is invalid.
    """
    folders = sorted(
        path
        for path in root.iterdir()
        if path.is_dir() and not path.name.startswith(("_", "."))
    )
    favourites = read_favourites(
        root=root,
        slugs=[folder.name for folder in folders],
    )
    return Catalog(
        exercises=[
            _load_exercise(
                folder=folder,
                favourite=folder.name in favourites,
                with_dry_runs=with_dry_runs,
            )
            for folder in folders
        ]
    )
