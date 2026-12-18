"""Corrections for imported Exercism exercises.

On Exercism you can read the test file, so some stubs leave out methods, arguments or error
messages that only the tests mention. Here the hidden tests stay hidden, so the starter and the
prompt have to say everything that the tests rely on.
"""

from __future__ import annotations

import re

# Tests that are left out.
DROPPED_TESTS = {
    # Expects a RecursionError, so it rejects a correct solution that uses a loop.
    "pascals-triangle": {"test_solution_is_recursive"},
}

# Text to replace in a stub: (old, new). Each old text must occur exactly once.
STARTER_FIXES: dict[str, list[tuple[str, str]]] = {
    "binary-search-tree": [
        (
            "        self.data = None\n        self.left = None\n        self.right = None\n",
            "        self.data = data\n        self.left = left\n        self.right = right\n",
        ),
    ],
    "go-counting": [
        (
            "\nclass Board:",
            '# The owner of an area: these are the names the tests use.\nBLACK = "B"\nWHITE = "W"\nNONE = ""\n\n\nclass Board:',
        ),
    ],
    "high-scores": [
        (
            "    def __init__(self, scores):\n        pass\n",
            "    def __init__(self, scores):\n        self.scores = scores\n\n"
            "    def latest(self):\n        pass\n\n"
            "    def personal_best(self):\n        pass\n\n"
            "    def personal_top_three(self):\n        pass\n",
        ),
    ],
    "kindergarten-garden": [
        (
            "    def __init__(self, diagram, students):\n        pass\n",
            "    def __init__(self, diagram, students=None):\n        pass\n\n    def plants(self, student):\n        pass\n",
        ),
    ],
    "linked-list": [
        (
            "class LinkedList:\n    def __init__(self):\n        pass\n",
            "class LinkedList:\n    def __init__(self):\n        pass\n\n"
            "    def __len__(self):\n        pass\n\n"
            "    def push(self, value):\n        pass\n\n"
            "    def pop(self):\n        pass\n\n"
            "    def shift(self):\n        pass\n\n"
            "    def unshift(self, value):\n        pass\n\n"
            "    def delete(self, value):\n        pass\n",
        ),
    ],
    "phone-number": [
        (
            "    def __init__(self, number):\n        pass\n",
            "    def __init__(self, number):\n        self.number = None\n        self.area_code = None\n\n"
            "    def pretty(self):\n        pass\n",
        ),
    ],
    "proverb": [("def proverb():", "def proverb(*items, qualifier):")],
    # Constants and points that are all None are all equal, so wrong answers would pass.
    "sublist": [
        ("SUBLIST = None\nSUPERLIST = None", 'SUBLIST = "sublist"\nSUPERLIST = "superlist"'),
        ("\nEQUAL = None\nUNEQUAL = None", '\nEQUAL = "equal"\nUNEQUAL = "unequal"'),
    ],
    "word-search": [
        ("        self.x = None\n        self.y = None\n", "        self.x = x\n        self.y = y\n"),
    ],
    "robot-simulator": [
        (
            "EAST = None\nNORTH = None\nWEST = None\nSOUTH = None\n",
            'EAST = "east"\nNORTH = "north"\nWEST = "west"\nSOUTH = "south"\n',
        ),
        (
            "    def __init__(self, direction=NORTH, x_pos=0, y_pos=0):\n        pass\n",
            "    def __init__(self, direction=NORTH, x_pos=0, y_pos=0):\n"
            "        self.direction = None\n        self.coordinates = None\n\n"
            "    def move(self, commands):\n        pass\n",
        ),
    ],
    "save-the-cow": [
        (
            "class GameStatus(Enum):\n    pass\n\nclass SaveTheCow:\n    def __init__(self):\n        pass\n\n    def guess(self):",
            'class GameStatus(Enum):\n    WIN = "win"\n    LOSE = "lose"\n    ONGOING = "ongoing"\n\n\n'
            "class GameOverError(RuntimeError):\n    pass\n\n\n"
            "class SaveTheCow:\n    def __init__(self, word):\n        self.remaining_guesses = 9\n\n"
            "    def guess(self, char):",
        ),
    ],
    "zipper": [
        ("    def set_value(self):", "    def set_value(self, value):"),
        ("    def set_left(self):", "    def set_left(self, tree):"),
        ("    def set_right(self):", "    def set_right(self, tree):"),
    ],
}

# Text to replace in a prompt: (old, new).
PROMPT_FIXES: dict[str, list[tuple[str, str]]] = {
    # A link whose target is missing.
    "matrix": [("[`class`][classes]", "`class`")],
}

# Links to pages that exist only on Exercism, such as [concept:python/classes]().
CONCEPT_LINK = re.compile(r"\[concept:[\w-]+/([\w-]+)\]\([^)]*\)")

# The app does not render HTML in a prompt.
LINE_BREAK = re.compile(r"[ \t]*<br ?/?>[ \t]*")

# Added to the end of the prompt, under "What the tests expect".
PROMPT_NOTES = {
    "binary-search-tree": "- `data()` returns the root `TreeNode`, and `sorted_data()` a list of the values in order.\n"
    "- An equal value goes to the left.\n"
    "- Keep `TreeNode.__str__` as it is, because the tests use it to compare trees.",
    "bowling": "- An invalid roll, or asking for the score too early, raises an exception. Any type and message will do.",
    "change": '- A negative target raises `ValueError("target can\'t be negative")`.',
    "circular-buffer": '- Reading from an empty buffer raises `BufferEmptyException("Circular buffer is empty")`.\n'
    '- Writing to a full buffer raises `BufferFullException("Circular buffer is full")`.',
    "forth": '- A malformed definition, such as redefining a number, raises `ValueError("illegal operation")`.',
    "go-counting": "- `territory` returns the owner and the set of `(x, y)` points.\n"
    "- `territories` returns a dictionary with the keys `BLACK`, `WHITE` and `NONE`, each with a set of points.",
    "high-scores": "- `scores` holds the list as it was given, and no method may change it.\n"
    "- `latest()` returns the last score, `personal_best()` the highest one, and `personal_top_three()` "
    "the three highest, from high to low.",
    "kindergarten-garden": "- `plants(student)` returns the names of the student's four plants, the first row first.\n"
    "- `students` is optional. When it is given, it can be in any order.",
    "linked-list": '- `pop` and `shift` on an empty list raise `IndexError("List is empty")`.\n'
    '- `delete` removes the first match, and raises `ValueError("Value not found")` when there is none.\n'
    "- `len()` of the list gives the number of values.",
    "palindrome-products": "- The functions return the palindrome and its factor pairs, in any order.\n"
    "- When there is no palindrome in the range, they return `None` and no factors.",
    "phone-number": "- `number` holds the ten digits, and `area_code` the first three.\n"
    "- `pretty()` returns the number as `(223)-456-7890`.",
    "pov": '- `from_pov` with an unknown node raises `ValueError("Tree could not be reoriented")`, and so does '
    "`path_to` when its start is unknown.\n"
    '- `path_to` raises `ValueError("No path found")` when its destination is unknown.',
    "relative-distance": '- An unknown person raises `ValueError("Person A not in family tree.")` or '
    '`ValueError("Person B not in family tree.")`.\n'
    '- Two people who are not related raise `ValueError("No connection between person A and person B.")`.',
    "robot-simulator": "- `coordinates` is the pair `(x, y)`, and `direction` is one of the four constants.\n"
    "- `move` takes a string of `R` (turn right), `L` (turn left) and `A` (advance).",
    "save-the-cow": "- `remaining_guesses` starts at 9. A wrong letter costs one, and so does a letter that was already guessed.\n"
    "- A wrong guess with none remaining loses the game, and `remaining_guesses` stays at 0.\n"
    "- `get_masked_word()` shows `_` for each letter still to be guessed.\n"
    '- A guess after the end raises `GameOverError("You cannot guess after the game is over.")`.',
    "tree-building": "The starter works, but it is slow and its error messages are unclear. The tests expect a `ValueError` with:\n\n"
    "- `Record id is invalid or out of order.` when the ids are not 0, 1, 2 and so on;\n"
    "- `Only root should have equal record and parent id.` when another record is its own parent;\n"
    "- `Node parent_id should be smaller than its record_id.` when a parent id is higher than the record's own.",
    "word-search": "- `search` returns the `Point` of the first letter and the `Point` of the last one, "
    "or `None` when the word is not there.\n"
    "- Points are compared with `==`, so keep `Point.__eq__` working. `x` is the column and `y` the row, both from 0.",
    "zipper": "- A tree is a dictionary with the keys `value`, `left` and `right`, and a missing child is `None`.\n"
    "- `left`, `right` and `up` return a zipper, or `None` when there is nothing there.\n"
    "- `set_value`, `set_left` and `set_right` return a zipper, so calls can be chained. "
    "`set_left` and `set_right` take a tree or `None`.",
}


def replaced(slug: str, text: str, fixes: list[tuple[str, str]]) -> str:
    for old, new in fixes:
        if text.count(old) != 1:
            raise SystemExit(f"{slug}: the text changed, so update the corrections: {old!r}")
        text = text.replace(old, new)
    return text


def fixed_starter(slug: str, starter: str) -> str:
    """Apply the corrections for one stub."""
    return replaced(slug, starter, STARTER_FIXES.get(slug, [])).lstrip("\n")


def fixed_prompt(slug: str, prompt: str) -> str:
    """Apply the corrections for one prompt, and add what only the tests mention."""
    prompt = CONCEPT_LINK.sub(r"\1", replaced(slug, prompt, PROMPT_FIXES.get(slug, [])))
    prompt = LINE_BREAK.sub("", prompt)
    note = PROMPT_NOTES.get(slug)
    return prompt if note is None else f"{prompt}\n## What the tests expect\n\n{note}\n"
