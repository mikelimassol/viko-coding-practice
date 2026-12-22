"""Import curated Exercism Python practice exercises into exercises/<slug>/.

Exercism's Python track and problem specifications are MIT licensed. The importer reads a local
clone of https://github.com/exercism/python and converts each curated exercise's generated
unittest file by parsing it with ``ast``: into {args, expected} cases for a function, or into
script cases for a class (``exercism_scripts.py``). It never imports or runs anything from the
clone.

Usage (standard library only, from the repo root):

    git clone --depth 1 https://github.com/exercism/python.git /path/to/exercism-python
    uv run --project backend python -I scripts/import_exercism.py /path/to/exercism-python

Re-running overwrites only the curated slugs below, and keeps what we wrote for them: explanation.md
and the dry run. A new slug needs explanation.md and _authoring/dry_run.py written by hand, and its dry
runs built (``build_dry_runs.py``), or the app refuses to start. Build them again if the samples changed. Verify the result with the sandbox suite
(``uv run --locked pytest -m sandbox`` from backend/), which runs every reference solution
against its cases (see PLAN.md, Phase 3 onwards).
"""

from __future__ import annotations

import argparse
import ast
import json
import re
import shutil
import sys
from pathlib import Path
from typing import Any

# ``python -I`` leaves the script's own folder out of the path.
sys.path.insert(0, str(Path(__file__).resolve().parent))

from exercism_extra_cases import EXTRA_CASES  # noqa: E402
from exercism_fixes import DROPPED_TESTS, fixed_prompt, fixed_starter  # noqa: E402
from exercism_samples import split_cases  # noqa: E402
from exercism_scripts import UnsupportedTest, script_cases  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parent.parent
EXAMPLE_COUNT = 2
MIN_HIDDEN = 3
ORDER_START = 100
# Reference solutions for these take over 0.25 s on some cases; leave room for slower attempts.
TIME_LIMITS_MS = {"alphametics": 5000, "killer-sudoku-helper": 5000}

# Curated, interview-relevant, function-style exercises, each with its pattern and topics (PLAN.md §4).
CURATED: dict[str, tuple[str, list[str]]] = {
    "anagram": ("arrays-hashing", ["strings", "dictionaries", "sorting"]),
    "isogram": ("arrays-hashing", ["strings", "dictionaries"]),
    "pangram": ("arrays-hashing", ["strings", "dictionaries"]),
    "word-count": ("arrays-hashing", ["strings", "dictionaries", "parsing"]),
    "acronym": ("arrays-hashing", ["strings", "parsing"]),
    "scrabble-score": ("arrays-hashing", ["dictionaries", "strings"]),
    "hamming": ("arrays-hashing", ["strings"]),
    "secret-handshake": ("bit-manipulation", ["bit-manipulation"]),
    "protein-translation": ("arrays-hashing", ["dictionaries", "parsing"]),
    "isbn-verifier": ("math-geometry", ["strings", "math"]),
    "rotational-cipher": ("math-geometry", ["strings", "math"]),
    "atbash-cipher": ("arrays-hashing", ["strings"]),
    "perfect-numbers": ("math-geometry", ["math"]),
    "sum-of-multiples": ("math-geometry", ["math"]),
    "prime-factors": ("math-geometry", ["math"]),
    "sieve": ("math-geometry", ["math"]),
    "nth-prime": ("math-geometry", ["math"]),
    "square-root": ("binary-search", ["math", "binary-search"]),
    "binary-search": ("binary-search", ["binary-search"]),
    "matching-brackets": ("stack", ["stack", "strings"]),
    "flatten-array": ("arrays-hashing", ["recursion"]),
    "series": ("sliding-window", ["sliding-window", "strings"]),
    "largest-series-product": ("sliding-window", ["sliding-window", "math"]),
    "all-your-base": ("math-geometry", ["math"]),
    "roman-numerals": ("greedy", ["greedy", "math"]),
    "run-length-encoding": ("arrays-hashing", ["strings"]),
    "transpose": ("math-geometry", ["matrix", "strings"]),
    "spiral-matrix": ("math-geometry", ["matrix", "simulation"]),
    "game-of-life": ("math-geometry", ["matrix", "simulation"]),
    "flower-field": ("math-geometry", ["matrix"]),
    "pythagorean-triplet": ("two-pointers", ["math"]),
    "affine-cipher": ("math-geometry", ["math", "strings"]),
    "crypto-square": ("math-geometry", ["strings", "matrix"]),
    "rail-fence-cipher": ("arrays-hashing", ["strings", "simulation"]),
    "variable-length-quantity": ("bit-manipulation", ["bit-manipulation"]),
    "say": ("math-geometry", ["recursion", "strings"]),
    "wordy": ("arrays-hashing", ["parsing"]),
    "ocr-numbers": ("arrays-hashing", ["parsing", "matrix"]),
    "tournament": ("arrays-hashing", ["dictionaries", "sorting", "parsing"]),
    "poker": ("arrays-hashing", ["sorting", "grouping"]),
    "change": ("dp-1d", ["dynamic-programming"]),
    "knapsack": ("dp-2d", ["dynamic-programming"]),
    "book-store": ("dp-1d", ["dynamic-programming", "greedy"]),
    "killer-sudoku-helper": ("backtracking", ["backtracking"]),
    "alphametics": ("backtracking", ["backtracking"]),
    "state-of-tic-tac-toe": ("math-geometry", ["matrix", "simulation"]),
    "rectangles": ("math-geometry", ["matrix"]),
    "satellite": ("trees", ["trees", "recursion"]),
    "camicia": ("arrays-hashing", ["queues", "simulation"]),
    "two-bucket": ("graphs", ["graphs"]),
    "forth": ("stack", ["stack", "parsing"]),
}

# Class-based exercises, and functions whose tests use constants or helpers. Each has its pattern,
# its topics and the name the exercise is about. Their tests become script cases.
CLASS_BASED: dict[str, tuple[str, list[str], str]] = {
    "linked-list": ("linked-lists", ["linked-lists", "design"], "LinkedList"),
    "simple-linked-list": ("linked-lists", ["linked-lists", "design"], "LinkedList"),
    "circular-buffer": ("linked-lists", ["queues", "design"], "CircularBuffer"),
    "binary-search-tree": ("trees", ["trees", "recursion"], "BinarySearchTree"),
    "zipper": ("trees", ["trees", "design"], "Zipper"),
    "pov": ("trees", ["trees", "recursion"], "Tree"),
    "tree-building": ("trees", ["trees", "sorting"], "BuildTree"),
    "word-search": ("graphs", ["matrix", "strings"], "WordSearch"),
    "connect": ("graphs", ["graphs", "matrix"], "ConnectGame"),
    "go-counting": ("graphs", ["graphs", "matrix"], "Board"),
    "relative-distance": ("graphs", ["graphs", "shortest-paths"], "RelativeDistance"),
    "dominoes": ("backtracking", ["backtracking", "graphs"], "can_chain"),
    "custom-set": ("arrays-hashing", ["dictionaries", "design"], "CustomSet"),
    "high-scores": ("arrays-hashing", ["sorting"], "HighScores"),
    "grade-school": ("arrays-hashing", ["dictionaries", "sorting", "design"], "School"),
    "bank-account": ("arrays-hashing", ["design", "simulation"], "BankAccount"),
    "kindergarten-garden": ("arrays-hashing", ["dictionaries", "strings"], "Garden"),
    "bowling": ("arrays-hashing", ["simulation", "design"], "BowlingGame"),
    "scale-generator": ("arrays-hashing", ["strings", "simulation"], "Scale"),
    "rest-api": ("arrays-hashing", ["dictionaries", "parsing", "design"], "RestAPI"),
    "phone-number": ("arrays-hashing", ["strings", "parsing"], "PhoneNumber"),
    "yacht": ("arrays-hashing", ["dictionaries"], "score"),
    "proverb": ("arrays-hashing", ["strings"], "proverb"),
    "save-the-cow": ("arrays-hashing", ["strings", "simulation", "design"], "SaveTheCow"),
    "sublist": ("sliding-window", ["sliding-window"], "sublist"),
    "pascals-triangle": ("dp-1d", ["dynamic-programming", "math"], "rows"),
    "allergies": ("bit-manipulation", ["bit-manipulation"], "Allergies"),
    "queen-attack": ("math-geometry", ["matrix", "math"], "Queen"),
    "robot-simulator": ("math-geometry", ["simulation"], "Robot"),
    "clock": ("math-geometry", ["math", "design"], "Clock"),
    "matrix": ("math-geometry", ["matrix", "parsing"], "Matrix"),
    "luhn": ("math-geometry", ["math", "strings"], "Luhn"),
    "palindrome-products": ("math-geometry", ["math"], "largest"),
}

ASSERT_VALUE = {
    "assertEqual",
    "assertIs",
    "assertCountEqual",
    "assertMultiLineEqual",
    "assertListEqual",
    "assertDictEqual",
}


def to_json(value: object) -> object:
    """Convert a literal to plain JSON, rejecting values that would not round-trip exactly."""
    if isinstance(value, (list, tuple)):
        return [to_json(item) for item in value]
    if isinstance(value, dict):
        if not all(isinstance(key, str) for key in value):
            raise UnsupportedTest("dict with non-string keys")
        return {key: to_json(item) for key, item in value.items()}
    if isinstance(value, float):
        raise UnsupportedTest("float value")
    if value is None or isinstance(value, (bool, int, str)):
        return value
    raise UnsupportedTest(f"unsupported value type {type(value).__name__}")


class _Substitute(ast.NodeTransformer):
    def __init__(self, env: dict[str, object]) -> None:
        self.env = env

    def visit_Name(self, node: ast.Name) -> ast.AST:
        if node.id in self.env:
            return ast.parse(repr(self.env[node.id]), mode="eval").body
        return node


def literal(node: ast.AST, env: dict[str, object]) -> object:
    """Evaluate a literal expression, substituting earlier local literal assignments."""
    expression = ast.parse(ast.unparse(node), mode="eval").body
    try:
        return ast.literal_eval(_Substitute(env).visit(expression))
    except ValueError as error:
        raise UnsupportedTest(f"not a literal: {ast.unparse(node)}") from error


def self_call(node: ast.AST, names: set[str]) -> ast.Call | None:
    """Return the node if it is a call to one of ``self.<names>``, otherwise None."""
    if (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and isinstance(node.func.value, ast.Name)
        and node.func.value.id == "self"
        and node.func.attr in names
    ):
        return node
    return None


def stub_signatures(source: str) -> dict[str, list[str]]:
    """Map each top-level function in the stub to its positional parameter names."""
    signatures = {}
    for node in ast.parse(source).body:
        if isinstance(node, ast.FunctionDef):
            arguments = node.args
            if arguments.vararg or arguments.kwarg or arguments.posonlyargs or arguments.kwonlyargs:
                continue
            signatures[node.name] = [argument.arg for argument in arguments.args]
    return signatures


def call_case(
    call: ast.AST,
    signatures: dict[str, list[str]],
    env: dict[str, object],
) -> tuple[str, dict[str, object]]:
    """Turn a stub call with literal arguments into (function, args in signature order)."""
    if not (isinstance(call, ast.Call) and isinstance(call.func, ast.Name) and call.func.id in signatures):
        raise UnsupportedTest("not a call to a stub function")
    parameters = signatures[call.func.id]
    if len(call.args) > len(parameters):
        raise UnsupportedTest("too many positional arguments")
    given = {name: to_json(literal(node, env)) for name, node in zip(parameters, call.args)}
    for keyword in call.keywords:
        if keyword.arg is None or keyword.arg not in parameters:
            raise UnsupportedTest("unknown keyword argument")
        given[keyword.arg] = to_json(literal(keyword.value, env))
    if set(given) != set(parameters):
        raise UnsupportedTest("defaulted parameters")
    return call.func.id, {name: given[name] for name in parameters}


def error_message(statements: list[ast.stmt], env: dict[str, object]) -> str | None:
    message = None
    for statement in statements:
        assertion = self_call(statement.value, {"assertEqual"}) if isinstance(statement, ast.Expr) else None
        if assertion is None:
            raise UnsupportedTest("unexpected statement after assertRaises")
        subject = ast.unparse(assertion.args[0])
        if subject == "type(err.exception)":
            continue
        if subject in {"err.exception.args[0]", "str(err.exception.args[0])"}:
            value = literal(assertion.args[1], env)
            if not isinstance(value, str):
                raise UnsupportedTest("non-string exception message")
            message = value
            continue
        raise UnsupportedTest("unexpected assertion after assertRaises")
    return message


def method_case(method: ast.FunctionDef, signatures: dict[str, list[str]]) -> dict[str, Any]:
    """Convert one test method into a case, or raise UnsupportedTest."""
    body = [
        statement
        for statement in method.body
        if not (isinstance(statement, ast.Expr) and isinstance(statement.value, ast.Constant))
    ]
    env: dict[str, object] = {}
    while (
        body
        and isinstance(body[0], ast.Assign)
        and len(body[0].targets) == 1
        and isinstance(body[0].targets[0], ast.Name)
    ):
        env[body[0].targets[0].id] = literal(body[0].value, env)
        body = body[1:]

    assertion = self_call(body[0].value, ASSERT_VALUE) if len(body) == 1 and isinstance(body[0], ast.Expr) else None
    if assertion is not None:
        if len(assertion.args) != 2 or assertion.keywords:
            raise UnsupportedTest("unexpected assertion shape")
        function, args = call_case(assertion.args[0], signatures, env)
        expected = literal(assertion.args[1], env)
        unordered = ast.unparse(assertion.func) == "self.assertCountEqual"
        if isinstance(expected, (set, frozenset)):
            expected, unordered = sorted(expected, key=repr), True
        case: dict[str, Any] = {"function": function, "args": args, "expected": to_json(expected)}
        if unordered:
            case["compare"] = "unordered"
        return case

    if body and isinstance(body[0], ast.With) and len(body[0].items) == 1:
        block = body[0]
        context = self_call(block.items[0].context_expr, {"assertRaises", "assertRaisesWithMessage"})
        if context is None:
            raise UnsupportedTest("unexpected with block")
        if len(block.body) != 1 or not isinstance(block.body[0], ast.Expr):
            raise UnsupportedTest("assertRaises around more than one call")
        if not isinstance(context.args[0], ast.Name):
            raise UnsupportedTest("unexpected exception expression")
        function, args = call_case(block.body[0].value, signatures, env)
        return {
            "function": function,
            "args": args,
            "error": {"type": context.args[0].id, "message": error_message(body[1:], env)},
        }

    raise UnsupportedTest("unsupported test body")


ADMONITION = re.compile(r"^~~~~exercism/(\w+)\n(.*?)\n~~~~$", re.MULTILINE | re.DOTALL)


def plain_admonitions(text: str) -> str:
    """Turn Exercism's ~~~~exercism/<kind> fences into standard Markdown blockquotes."""

    def quote(match: re.Match[str]) -> str:
        lines = [f"**{match.group(1).capitalize()}:**", ""] + match.group(2).strip().splitlines()
        return "\n".join(f"> {line}".rstrip() for line in lines)

    return ADMONITION.sub(quote, text)


def dump_cases(cases: list[dict]) -> str:
    """One case per line, so diffs and reviews stay readable."""
    return "[\n" + ",\n".join(f"  {json.dumps(case, ensure_ascii=False)}" for case in cases) + "\n]\n"


def read_docs(exercise: Path) -> str:
    """Join the exercise's introduction, instructions and Python-specific notes into one prompt."""
    docs = exercise / ".docs"
    parts = []
    for name in ("introduction.md", "instructions.md", "instructions.append.md"):
        path = docs / name
        if path.exists():
            text = path.read_text().strip()
            if name == "introduction.md" and not text.startswith("#"):
                text = "# Introduction\n\n" + text
            parts.append(text)
    return plain_admonitions("\n\n".join(parts)) + "\n"


def difficulty(level: int) -> str:
    if level <= 3:
        return "easy"
    if level <= 6:
        return "medium"
    return "hard"


def call_text(function: str, args: dict[str, object]) -> str:
    return f"{function}({', '.join(repr(value) for value in args.values())})"


def top_level_names(source: str) -> set[str]:
    """Name what a stub defines: functions, classes and constants."""
    names = set()
    for node in ast.parse(source).body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            names.add(node.name)
        elif isinstance(node, ast.Assign):
            names.update(target.id for target in node.targets if isinstance(target, ast.Name))
    return names


def function_cases(stub: str, tests: str) -> tuple[list[dict[str, Any]], list[str], str, list[str]]:
    """Return (cases, exports, entrypoint, skipped test names) for a function-style exercise."""
    signatures = stub_signatures(stub)
    cases: list[dict[str, Any]] = []
    skipped: list[str] = []
    for node in ast.parse(tests).body:
        if not isinstance(node, ast.ClassDef):
            continue
        for method in node.body:
            if isinstance(method, ast.FunctionDef) and method.name.startswith("test"):
                try:
                    cases.append(method_case(method, signatures))
                except UnsupportedTest:
                    skipped.append(method.name)
    exports = list(dict.fromkeys(case["function"] for case in cases))
    entrypoint = next(name for name in signatures if name in exports)
    for case in cases:
        if len(exports) == 1:
            del case["function"]
    return cases, exports, entrypoint, skipped


def script_exports(stub: str, cases: list[dict[str, Any]]) -> list[str]:
    """List the stub's names that the scripts use, in the order they first appear."""
    names = [
        node.id
        for case in cases
        for step in case["script"]
        for node in ast.walk(ast.parse(step["run"]))
        if isinstance(node, ast.Name)
    ]
    return [name for name in dict.fromkeys(names) if name in top_level_names(stub)]


def example(case: dict[str, Any], entrypoint: str) -> dict[str, Any]:
    """Show a sample case as an example under the prompt."""
    if "script" in case:
        checks = [index for index, step in enumerate(case["script"]) if "expected" in step]
        # Stop at the first check if a later step raises, because an example shows only values.
        last = checks[0] if any("error" in step for step in case["script"]) else checks[-1]
        steps = case["script"][: last + 1]
        shown, output = "\n".join(step["run"] for step in steps), steps[-1]["expected"]
    else:
        shown, output = call_text(case.get("function", entrypoint), case["args"]), case["expected"]
    return {"input": shown, "output": repr(output), "explanation": None}


def build_exercise(
    track: Path,
    slug: str,
    pattern: str,
    topics: list[str],
    script_entrypoint: str | None,
    track_entry: dict,
    order: int,
) -> tuple[dict, dict[str, str], list[str]]:
    """Return (exercise.json, files to write, skipped test names) for one curated exercise.

    ``script_entrypoint`` is set for the exercises whose tests become scripts.
    """
    exercise = track / "exercises" / "practice" / slug
    config = json.loads((exercise / ".meta" / "config.json").read_text())
    stub_source = fixed_starter(slug, (exercise / config["files"]["solution"][0]).read_text())
    test_source = (exercise / config["files"]["test"][0]).read_text()
    example_source = (exercise / config["files"]["example"][0]).read_text()
    if script_entrypoint is None:
        cases, exports, entrypoint, skipped = function_cases(stub_source, test_source)
    else:
        cases, skipped = script_cases(slug, test_source, DROPPED_TESTS.get(slug, set()))
        exports, entrypoint = script_exports(stub_source, cases), script_entrypoint
    samples, hidden = split_cases(slug, cases)
    hidden += EXTRA_CASES.get(slug, [])
    if len(hidden) < MIN_HIDDEN:
        raise SystemExit(f"{slug}: too few convertible cases ({len(cases)}, skipped {len(skipped)})")

    compare = "exact"
    if all(case.get("compare") == "unordered" for case in cases):
        compare = "unordered"
        for case in cases:
            del case["compare"]

    examples: list[dict[str, Any]] = []
    for shown in (example(case, entrypoint) for case in samples[:EXAMPLE_COUNT]):
        if shown not in examples:
            examples.append(shown)
    metadata = {
        "slug": slug,
        "title": track_entry["name"],
        "difficulty": difficulty(track_entry["difficulty"]),
        "topics": topics,
        "pattern": pattern,
        "entrypoint": entrypoint,
        "exports": exports,
        "constraints": [],
        "examples": examples,
        "compare": compare,
        "timeLimitMs": TIME_LIMITS_MS.get(slug, 2000),
        "order": order,
        "source": {
            "name": "Exercism",
            "url": f"https://github.com/exercism/python/tree/main/exercises/practice/{slug}",
            "license": "MIT",
            "originalSource": config.get("source"),
            "originalSourceUrl": config.get("source_url"),
        },
    }
    files = {
        "prompt.md": fixed_prompt(slug, read_docs(exercise)),
        "starter.py": stub_source,
        "solution.py": example_source,
        "samples.json": dump_cases(samples),
        "hidden.json": dump_cases(hidden),
    }
    return metadata, files, skipped


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("track", type=Path, help="local clone of github.com/exercism/python")
    parser.add_argument("--dest", type=Path, default=REPO_ROOT / "exercises")
    options = parser.parse_args()

    track_config = json.loads((options.track / "config.json").read_text())
    entries = {entry["slug"]: entry for entry in track_config["exercises"]["practice"]}
    options.dest.mkdir(exist_ok=True)

    report = []
    curated: dict[str, tuple[str, list[str], str | None]] = {
        **{slug: (pattern, topics, None) for slug, (pattern, topics) in CURATED.items()},
        **CLASS_BASED,
    }
    for index, (slug, (pattern, topics, script_entrypoint)) in enumerate(curated.items()):
        entry = entries[slug]
        if entry.get("status") == "deprecated":
            raise SystemExit(f"{slug} is deprecated in the Exercism track; remove it from the curated list")
        metadata, files, skipped = build_exercise(
            track=options.track,
            slug=slug,
            pattern=pattern,
            topics=topics,
            script_entrypoint=script_entrypoint,
            track_entry=entry,
            order=ORDER_START + index,
        )
        target = options.dest / slug
        # Written by us, so it has to survive a re-import.
        for name in ("explanation.md", "dry_run.json", "_authoring/dry_run.py"):
            if (target / name).exists():
                files[name] = (target / name).read_text()
        if target.exists():
            shutil.rmtree(target)
        target.mkdir()
        (target / "exercise.json").write_text(json.dumps(metadata, indent=2, ensure_ascii=False) + "\n")
        for name, content in files.items():
            (target / name).parent.mkdir(exist_ok=True)
            (target / name).write_text(content)
        samples = json.loads(files["samples.json"])
        hidden = json.loads(files["hidden.json"])
        report.append(
            f"{slug:26} {metadata['difficulty']:6} samples={len(samples)} hidden={len(hidden):3} skipped={len(skipped)}"
        )

    shutil.copyfile(options.track / "LICENSE", options.dest / "LICENSE-exercism")
    print("\n".join(report))
    print(f"Imported {len(report)} exercises into {options.dest}", file=sys.stderr)


if __name__ == "__main__":
    main()
