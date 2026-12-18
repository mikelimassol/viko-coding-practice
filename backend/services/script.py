"""Check the lines of a script case before anything runs them."""

import ast
import builtins

from services.models import ScriptCase

_BUILTINS = frozenset(dir(builtins))


def check_script(
    case: ScriptCase,
    exports: list[str],
) -> None:
    """Check that each line is valid Python and uses only names that exist by then.

    Args:
        case: The script case.
        exports: The names the solution defines.

    Raises:
        ValueError: If a line is not valid, uses an unknown name, or has an expected
            value without being an expression.
    """
    known = _BUILTINS.union(exports)
    for number, step in enumerate(
        case.script,
        start=1,
    ):
        try:
            tree = ast.parse(source=step.run)
        except SyntaxError as error:
            raise ValueError(f"step {number}: not valid Python: {error}") from error
        if step.checks_value and not (
            len(tree.body) == 1 and isinstance(tree.body[0], ast.Expr)
        ):
            raise ValueError(f"step {number}: has a value but is not an expression")
        used, defined = _names(tree=tree)
        unknown = used - known - defined
        if unknown:
            raise ValueError(f"step {number}: unknown names {sorted(unknown)}")
        known |= defined


def _names(tree: ast.Module) -> tuple[set[str], set[str]]:
    """List the names a line reads and the names it sets.

    Args:
        tree: The parsed line.

    Returns:
        The names read, and the names set, loop variables and parameters included.
    """
    used: set[str] = set()
    defined: set[str] = set()
    for node in ast.walk(node=tree):
        if isinstance(node, ast.Name):
            (used if isinstance(node.ctx, ast.Load) else defined).add(node.id)
        elif isinstance(node, ast.arg):
            defined.add(node.arg)
        elif isinstance(node, ast.alias):
            defined.add(node.asname or node.name.partition(".")[0])
    return used, defined
