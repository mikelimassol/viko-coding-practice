"""Run must notice every function that the user has to write.

The samples must call it, and the reference solution with that function emptied must
fail on the samples alone. Submit checks the samples too, so it fails as well.
"""

import ast
import re

import pytest

from services.catalog import load_catalog
from services.models import (
    Exercise,
    ScriptCase,
)
from tests.helpers import (
    REPO_ROOT,
    JudgeCode,
)

CATALOG = load_catalog(root=REPO_ROOT / "exercises")


def functions_of(tree: ast.Module) -> dict[str, ast.FunctionDef]:
    """Find the top-level functions and the methods of top-level classes.

    Args:
        tree: The parsed source.

    Returns:
        The functions by name, such as ``find`` or ``LinkedList.pop``. An exception
        class is left out, because ``raise`` works without its ``__init__``.
    """
    found = {}
    for node in tree.body:
        if isinstance(node, ast.FunctionDef):
            found[node.name] = node
        elif isinstance(node, ast.ClassDef) and not any(
            ast.unparse(base).endswith(("Error", "Exception")) for base in node.bases
        ):
            for item in node.body:
                if isinstance(item, ast.FunctionDef):
                    found[f"{node.name}.{item.name}"] = item
    return found


def is_empty(function: ast.FunctionDef) -> bool:
    """Tell whether a function has only a docstring and ``pass``."""
    return all(
        isinstance(statement, ast.Pass)
        or (
            isinstance(statement, ast.Expr)
            and isinstance(statement.value, ast.Constant)
        )
        for statement in function.body
    )


def without(
    solution: str,
    name: str,
) -> str:
    """Empty one function of a solution."""
    tree = ast.parse(source=solution)
    functions_of(tree=tree)[name].body = [ast.Pass()]
    return ast.unparse(tree)


def is_called(
    exercise: Exercise,
    name: str,
) -> bool:
    """Tell whether a sample calls a function by name.

    Args:
        exercise: The exercise.
        name: The function, such as ``find`` or ``LinkedList.pop``.

    Returns:
        True when a sample does. Special methods count as called, because ``len(x)``
        and ``x == y`` don't name them.
    """
    method = name.rpartition(".")[2]
    if method.startswith("__"):
        return True
    for case in exercise.samples:
        if not isinstance(case, ScriptCase):
            if exercise.function_for(case=case) == name:
                return True
        elif any(
            re.search(
                pattern=rf"\b{method}\b",
                string=step.run,
            )
            for step in case.script
        ):
            return True
    return False


# Its starter already works, so there is no empty function to find.
COMPLETE_STARTERS = {"tree-building"}

REQUIRED = [
    (exercise.meta.slug, name)
    for exercise in CATALOG.all()
    for name, function in functions_of(tree=ast.parse(source=exercise.starter)).items()
    if is_empty(function=function)
]


def test_every_exercise_has_a_function_to_write() -> None:
    slugs = {exercise.meta.slug for exercise in CATALOG.all()}
    assert slugs - {slug for slug, _ in REQUIRED} == COMPLETE_STARTERS


@pytest.mark.parametrize(("slug", "name"), REQUIRED)
def test_the_samples_call_the_function(
    slug: str,
    name: str,
) -> None:
    assert is_called(
        exercise=CATALOG.get(slug=slug),
        name=name,
    )


@pytest.mark.parametrize(("slug", "name"), REQUIRED)
def test_run_fails_while_a_function_is_empty(
    judge_code: JudgeCode,
    slug: str,
    name: str,
) -> None:
    exercise = CATALOG.get(slug=slug)
    code = without(
        solution=exercise.solution,
        name=name,
    )
    assert judge_code(exercise, "run", code).verdict in (
        "wrong_answer",
        "runtime_error",
        "timeout",
    )
