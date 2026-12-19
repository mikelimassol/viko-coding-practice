"""Check the lines of a script case before anything runs them."""

import ast
import builtins
import symtable

from services.models import ScriptCase

# Python's start-up adds these, but the harness runs without it.
_SITE_NAMES = {"copyright", "credits", "exit", "help", "license", "quit"}
_BUILTINS = frozenset(dir(builtins)) - _SITE_NAMES


def check_script(
    case: ScriptCase,
    names: list[str],
) -> None:
    """Check that each line is valid Python and uses only names that exist by then.

    Args:
        case: The script case.
        names: The names that exist before the first line.

    Raises:
        ValueError: If a line is not valid, uses an unknown name, or has an expected
            value without being an expression.
    """
    known = _BUILTINS.union(names)
    for number, step in enumerate(
        case.script,
        start=1,
    ):
        _check_syntax(
            line=step.run,
            mode="exec",
            problem=f"step {number}: not valid Python",
        )
        if step.checks_value:
            _check_syntax(
                line=step.run,
                mode="eval",
                problem=f"step {number}: has a value but is not an expression",
            )
        used, defined = _names(line=step.run)
        unknown = used - known - defined
        if unknown:
            raise ValueError(f"step {number}: unknown names {sorted(unknown)}")
        known |= defined


def _check_syntax(
    line: str,
    mode: str,
    problem: str,
) -> None:
    """Compile a line the way the harness does. Nothing runs.

    Args:
        line: The line.
        mode: ``exec`` for a statement, ``eval`` for an expression.
        problem: The start of the error message.

    Raises:
        ValueError: If the line does not compile.
    """
    try:
        compile(
            source=line,
            filename="<test>",
            mode=mode,
        )
    except SyntaxError as error:
        raise ValueError(f"{problem}: {error}") from error


def _names(line: str) -> tuple[set[str], set[str]]:
    """List the names a line needs and the names it leaves for later steps.

    Args:
        line: The line.

    Returns:
        The names read, also inside functions and comprehensions, and the names set
        at the top level.
    """
    top = symtable.symtable(
        line,
        "<test>",
        "exec",
    )
    used = {symbol.get_name() for symbol in top.get_symbols() if symbol.is_referenced()}
    defined = {
        symbol.get_name()
        for symbol in top.get_symbols()
        if symbol.is_assigned() or symbol.is_imported()
    }
    inner = top.get_children()
    while inner:
        scope = inner.pop()
        inner.extend(scope.get_children())
        used |= {
            symbol.get_name()
            for symbol in scope.get_symbols()
            if symbol.is_global() and symbol.is_referenced()
        }
    # symtable lists a comprehension's variables with the top level's names.
    loop_names = {
        name.id
        for node in ast.walk(node=ast.parse(source=line))
        if isinstance(node, ast.comprehension)
        for name in ast.walk(node=node.target)
        if isinstance(name, ast.Name)
    }
    return used - loop_names, defined - loop_names
