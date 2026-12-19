"""Inputs only: the expected values come from solution.py."""

import random


NEW = "editor = UndoableEditor()"
TEXT = {"check": "editor.text()"}
UNDO = {"check": "editor.undo()"}
REDO = {"check": "editor.redo()"}


def random_script(rng):
    lines = [NEW]
    for _ in range(rng.randint(8, 20)):
        choice = rng.random()
        if choice < 0.35:
            text = "".join(rng.choices("abc ", k=rng.randint(0, 3)))
            lines.append(f"editor.type({text!r})")
        elif choice < 0.55:
            lines.append(f"editor.delete({rng.randint(0, 4)})")
        else:
            lines.append(UNDO if choice < 0.8 else REDO)
        lines.append(TEXT)
    return {"script": lines}


def generate(seed):
    rng = random.Random(seed)
    samples = [
        {
            "script": [
                NEW,
                'editor.type("cat")',
                "editor.delete(1)",
                UNDO,
                REDO,
                TEXT,
            ]
        },
        {
            "script": [
                NEW,
                'editor.type("to")',
                'editor.type("day")',
                UNDO,
                'editor.type("night")',
                REDO,
                TEXT,
            ]
        },
    ]
    small = [
        {"script": [NEW, TEXT, UNDO, REDO, TEXT]},
        # Deleting more than there is, then bringing back exactly what was there.
        {"script": [NEW, 'editor.type("ab")', "editor.delete(9)", TEXT, UNDO, TEXT]},
        # Calls that change nothing are not edits.
        {
            "script": [
                NEW,
                'editor.type("ab")',
                'editor.type("")',
                "editor.delete(0)",
                UNDO,
                TEXT,
                UNDO,
            ]
        },
        # They keep what can be redone, too.
        {
            "script": [
                NEW,
                'editor.type("ab")',
                UNDO,
                "editor.delete(3)",
                'editor.type("")',
                REDO,
                TEXT,
            ]
        },
        {
            "script": [
                NEW,
                'editor.type("a")',
                'editor.type("b")',
                'editor.type("c")',
                UNDO,
                UNDO,
                TEXT,
                REDO,
                TEXT,
                REDO,
                REDO,
                TEXT,
            ]
        },
        # Two editors don't share anything.
        {
            "script": [
                NEW,
                "other = UndoableEditor()",
                'editor.type("a")',
                {"check": "other.text()"},
                {"check": "other.undo()"},
                UNDO,
                {"check": "other.redo()"},
                {"check": "other.text()"},
                REDO,
                TEXT,
            ]
        },
    ]
    small += [random_script(rng) for _ in range(12)]
    # Many small edits of a long text.
    large = [
        {
            "script": [
                NEW,
                'editor.type("x" * 190_000)',
                "for n in range(3_000): editor.type(str(n % 10))",
                "for n in range(1_000): editor.delete(2)",
                "for n in range(2_500): editor.undo()",
                "for n in range(1_200): editor.redo()",
                {"check": "len(editor.text())"},
                {"check": "editor.text()[-20:]"},
            ]
        }
    ]
    return {"samples": samples, "small": small, "large": large}
