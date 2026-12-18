"""Turn a class-based Exercism test method into a script case (PLAN.md §4).

Each statement of the test becomes one line of Python. An assertion becomes the checked
expression with its expected value. Calls to the test class's own helper methods are replaced
by the helper's body. Nothing from the clone is imported or run.
"""

from __future__ import annotations

import ast
import copy
from typing import Any


class UnsupportedTest(Exception):
    """A test method that does not fit the case shape."""


# Simpler versions of helper methods that branch, loop or compare inside themselves.
HELPERS = {
    "binary-search-tree": """
def assertTreeEqual(self, actual, expected):
    self.assertEqual(str(actual), str(expected))
""",
    "palindrome-products": """
def assertFactorsEqual(self, actual, expected):
    self.assertCountEqual({tuple(sorted(pair)) for pair in actual}, expected)
""",
    "dominoes": """
def assert_correct_chain(self, dominoes, chain):
    self.assertTrue(sorted(map(sorted, chain)) == sorted(map(sorted, dominoes)))
    self.assertTrue(all(left[1] == right[0] for left, right in zip(chain, chain[1:] + chain[:1])))

def refute_correct_chain(self, dominoes, chain):
    self.assertIsNone(chain)
""",
}

EQUAL = {
    "assertEqual",
    "assertIs",
    "assertCountEqual",
    "assertMultiLineEqual",
    "assertListEqual",
    "assertDictEqual",
    "assertSetEqual",
}
OPERATORS = {"assertIn": "in", "assertNotIn": "not in", "assertNotEqual": "!="}
CONSTANT_NODES = (
    ast.Constant,
    ast.List,
    ast.Tuple,
    ast.Dict,
    ast.Set,
    ast.Subscript,
    ast.Slice,
    ast.UnaryOp,
    ast.USub,
    ast.BinOp,
    ast.Add,
    ast.Sub,
    ast.Mult,
    ast.Load,
)


class Substitute(ast.NodeTransformer):
    """Replace names with expressions."""

    def __init__(self, values: dict[str, ast.expr]) -> None:
        self.values = values

    def visit_Name(self, node: ast.Name) -> ast.AST:
        value = self.values.get(node.id)
        if value is None or (isinstance(node.ctx, ast.Store) and not isinstance(value, ast.Name)):
            return node
        if isinstance(value, ast.Name):
            return ast.Name(id=value.id, ctx=node.ctx)
        return copy.deepcopy(value)


class DropModule(ast.NodeTransformer):
    """Turn ``yacht.score`` into ``score`` for tests that import the whole module."""

    def __init__(self, module: str) -> None:
        self.module = module

    def visit_Attribute(self, node: ast.Attribute) -> ast.AST:
        if isinstance(node.value, ast.Name) and node.value.id == self.module:
            return ast.Name(id=node.attr, ctx=node.ctx)
        return self.generic_visit(node)


def substituted(node: Any, values: dict[str, ast.expr]) -> Any:
    return Substitute(values).visit(copy.deepcopy(node))


def constant(node: ast.expr) -> Any:
    """Work out an expression made only of literals; raise UnsupportedTest for anything else."""
    if isinstance(node, ast.Call) and ast.unparse(node) == "set()":
        return set()
    if not all(isinstance(child, CONSTANT_NODES) for child in ast.walk(node)):
        raise UnsupportedTest(f"not a constant: {ast.unparse(node)}")
    return eval(ast.unparse(node), {"__builtins__": {}})


def to_result(value: Any) -> Any:
    """Write a value as the harness reports it (PLAN.md §4)."""
    if isinstance(value, (set, frozenset)):
        return [to_result(item) for item in sorted(value)]
    if isinstance(value, (list, tuple)):
        return [to_result(item) for item in value]
    if isinstance(value, dict):
        if not all(isinstance(key, str) for key in value):
            raise UnsupportedTest("dict with non-string keys")
        return {key: to_result(item) for key, item in value.items()}
    if value is None or isinstance(value, (bool, int, float, str)):
        return value
    raise UnsupportedTest(f"unsupported value type {type(value).__name__}")


def self_method(node: ast.AST) -> str | None:
    """Name the method if the node is a call to ``self.<method>(...)``."""
    if (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and isinstance(node.func.value, ast.Name)
        and node.func.value.id == "self"
    ):
        return node.func.attr
    return None


def names_in(source: str) -> set[str]:
    return {node.id for node in ast.walk(ast.parse(source)) if isinstance(node, ast.Name)}


class Converter:
    """Converts the statements of one test method into steps."""

    def __init__(self, helpers: dict[str, ast.FunctionDef], constants: dict[str, ast.expr]) -> None:
        self.helpers = helpers
        self.constants = dict(constants)
        self.local_constants: set[str] = set()
        self.steps: list[dict[str, Any]] = []

    def add(self, node: ast.AST | str, **expectation: Any) -> None:
        self.steps.append({"run": node if isinstance(node, str) else ast.unparse(node), **expectation})

    def convert(self, statements: list[ast.stmt]) -> None:
        position = 0
        while position < len(statements):
            statement = statements[position]
            position += 1
            if isinstance(statement, ast.With):
                following = []
                aliases: dict[str, ast.expr] = {}
                while position < len(statements):
                    line = substituted(statements[position], aliases)
                    if "err.exception" not in ast.unparse(line):
                        break
                    if isinstance(line, ast.Assign) and isinstance(line.targets[0], ast.Name):
                        aliases[line.targets[0].id] = line.value
                    else:
                        following.append(line)
                    position += 1
                self.raising(statement, following)
            elif isinstance(statement, ast.For):
                self.loop(statement)
            elif isinstance(statement, ast.Assign):
                self.assign(statement)
            elif isinstance(statement, ast.Expr):
                self.expression(statement.value)
            else:
                raise UnsupportedTest(f"unsupported statement {type(statement).__name__}")

    def assign(self, statement: ast.Assign) -> None:
        target = statement.targets[0]
        method = self_method(statement.value)
        if method is not None:
            if not isinstance(target, ast.Name):
                raise UnsupportedTest("helper result unpacked")
            self.inline(method, statement.value, target)
            return
        self.add(statement)
        if isinstance(target, ast.Name):
            try:
                constant(substituted(statement.value, self.constants))
            except UnsupportedTest:
                self.constants.pop(target.id, None)
            else:
                self.constants[target.id] = substituted(statement.value, self.constants)
                self.local_constants.add(target.id)

    def inline(self, method: str, call: ast.Call, target: ast.Name | None) -> None:
        """Convert a helper's body, with its parameters replaced by the call's arguments."""
        if method not in self.helpers:
            raise UnsupportedTest(f"unknown helper {method}")
        helper = self.helpers[method]
        parameters = [argument.arg for argument in helper.args.args[1:]]
        values: dict[str, ast.expr] = dict(zip(parameters, call.args))
        values.update({keyword.arg: keyword.value for keyword in call.keywords if keyword.arg})
        body = list(helper.body)
        if body and isinstance(body[-1], ast.Return):
            returned = body.pop()
            if target is None or not isinstance(returned.value, ast.Name):
                raise UnsupportedTest("unsupported helper result")
            values[returned.value.id] = target
        self.convert([substituted(statement, values) for statement in body])

    def loop(self, statement: ast.For) -> None:
        if not isinstance(statement.target, ast.Name):
            raise UnsupportedTest("loop over more than one name")
        if "self." not in ast.unparse(statement):
            if len(statement.body) != 1:
                raise UnsupportedTest("loop with more than one statement")
            items = substituted(statement.iter, self.constants)
            if ast.unparse(items) != "[]":
                self.add(f"for {statement.target.id} in {ast.unparse(items)}: {ast.unparse(statement.body[0])}")
            return
        call = statement.iter
        if not (isinstance(call, ast.Call) and ast.unparse(call.func) == "range" and len(call.args) == 1):
            raise UnsupportedTest("loop with assertions over something other than range")
        for number in range(constant(call.args[0])):
            values: dict[str, ast.expr] = {statement.target.id: ast.Constant(number)}
            self.convert([substituted(line, values) for line in statement.body])

    def expression(self, value: ast.expr) -> None:
        method = self_method(value)
        if method is None:
            if not isinstance(value, ast.Constant):
                self.add(value)
            return
        assert isinstance(value, ast.Call)
        arguments = value.args
        if method in EQUAL:
            self.equal(arguments[0], arguments[1], unordered=method == "assertCountEqual")
        elif method in OPERATORS:
            left, right = (ast.unparse(argument) for argument in arguments[:2])
            self.add(f"{left} {OPERATORS[method]} {right}", expected=True)
        elif method in {"assertTrue", "assertFalse"}:
            self.add(arguments[0], expected=method == "assertTrue")
        elif method == "assertIsNone":
            self.add(arguments[0], expected=None)
        else:
            self.inline(method, value, None)

    def equal(self, actual: ast.expr, expected: ast.expr, unordered: bool) -> None:
        try:
            value = to_result(constant(substituted(expected, self.constants)))
        except UnsupportedTest:
            self.add(f"{ast.unparse(actual)} == {ast.unparse(expected)}", expected=True)
            return
        if unordered:
            self.add(f"sorted({ast.unparse(actual)})", expected=sorted(value))
        else:
            self.add(actual, expected=value)

    def raising(self, block: ast.With, following: list[ast.stmt]) -> None:
        context = block.items[0].context_expr
        if self_method(context) not in {"assertRaises", "assertRaisesWithMessage"}:
            raise UnsupportedTest("unexpected with block")
        assert isinstance(context, ast.Call)
        name, message = ast.unparse(context.args[0]), None
        code = [line for line in block.body if "err.exception" not in ast.unparse(line)]
        # Some tests check the exception inside the block by mistake, where it never runs.
        for line in [line for line in block.body if line not in code] + following:
            assert isinstance(line, ast.Expr) and isinstance(line.value, ast.Call)
            subject, value = (ast.unparse(argument) for argument in line.value.args[:2])
            if subject == "type(err.exception)":
                name = value
            elif "args[0]" in subject:
                message = constant(line.value.args[1])
            else:
                raise UnsupportedTest(f"unexpected check of the exception: {subject}")
        before = len(self.steps)
        self.convert(code)
        if len(self.steps) == before or "expected" in self.steps[-1]:
            raise UnsupportedTest("nothing to raise")
        self.steps[-1]["error"] = {"type": name, "message": message}

    def finish(self) -> list[dict[str, Any]]:
        """Drop the constants that no line uses, because they went into the expected values."""
        steps: list[dict[str, Any]] = []
        for position, step in enumerate(self.steps):
            statement = ast.parse(step["run"]).body[0]
            if isinstance(statement, ast.Assign) and isinstance(statement.targets[0], ast.Name):
                name = statement.targets[0].id
                later = [names_in(other["run"]) for other in self.steps[position + 1 :]]
                if name in self.local_constants and not any(name in names for names in later):
                    continue
            steps.append(step)
        if any("json" in names_in(step["run"]) for step in steps):
            steps.insert(0, {"run": "import json"})
        return steps


def script_cases(slug: str, test_source: str, dropped: frozenset[str] | set[str] = frozenset()) -> tuple[list[dict[str, Any]], list[str]]:
    """Convert every test method of a test file, except the ``dropped`` ones.

    Returns the script cases, and the names of the tests that could not be converted.
    """
    tree = ast.parse(test_source)
    module = slug.replace("-", "_")
    if any(isinstance(node, ast.Import) and node.names[0].name == module for node in tree.body):
        tree = DropModule(module).visit(tree)
    constants = {
        node.targets[0].id: node.value
        for node in tree.body
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name)
    }
    methods = [
        node
        for parent in tree.body
        if isinstance(parent, ast.ClassDef)
        for node in parent.body
        if isinstance(node, ast.FunctionDef)
    ]
    replaced = ast.parse(HELPERS.get(slug, "")).body
    helpers = {
        node.name: node
        for node in methods + replaced
        if isinstance(node, ast.FunctionDef) and not node.name.startswith("test")
    }
    cases, skipped = [], []
    for method in methods:
        if not method.name.startswith("test") or method.name in dropped:
            continue
        converter = Converter(helpers, constants)
        try:
            converter.convert(method.body)
            cases.append({"script": converter.finish()})
        except UnsupportedTest as error:
            skipped.append(f"{method.name}: {error}")
    return cases, skipped
