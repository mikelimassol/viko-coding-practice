"""Our own hidden cases for imported exercises, added after Exercism's.

Each one rejects a mistake that all of Exercism's tests accept. Kept apart from the imported
cases, so that a re-import keeps them.
"""

from __future__ import annotations

from typing import Any

Case = dict[str, Any]


def value(expected: Any, **args: Any) -> Case:
    """A call of the exercise's function, with the arguments in signature order."""
    return {"args": args, "expected": expected}


def script(*lines: str | tuple[str, Any]) -> Case:
    """A script. A line is code to run, or (code, expected value)."""
    return {"script": [{"run": line} if isinstance(line, str) else {"run": line[0], "expected": line[1]} for line in lines]}


def winner(expected: str, *rows: str) -> Case:
    """A Connect board and its winner."""
    return script(f"game = ConnectGame({chr(10).join(rows)!r})", ("game.get_winner()", expected))


NEW_LIST = "lst = LinkedList()"

EXTRA_CASES: dict[str, list[Case]] = {
    # An amount of 1 is the smallest valid one.
    "bank-account": [
        script(
            "account = BankAccount()",
            "account.open()",
            "account.deposit(1)",
            ("account.get_balance()", 1),
            "account.withdraw(1)",
            ("account.get_balance()", 0),
        ),
    ],
    # Every position is found, so no step of the search may skip a value.
    "binary-search": [
        value(position, search_list=[1, 3, 4, 6, 8, 9, 11], value=number)
        for position, number in ((1, 3), (2, 4), (4, 8), (5, 9))
    ],
    # O can win by stepping to either of the two cells below.
    "connect": [
        winner("O", "X O", " . O"),
        winner("O", "X O", " O X"),
    ],
    # A valid ISBN whose sum is a multiple of 11 but not of 12.
    "isbn-verifier": [value(True, isbn="0-13-110362-8")],
    "linked-list": [
        # Deleting the first value moves the head.
        script(NEW_LIST, "lst.push(97)", "lst.push(101)", "lst.delete(97)", ("lst.shift()", 101), ("len(lst)", 0)),
        # A list emptied by pop starts afresh.
        script(NEW_LIST, "lst.push(41)", ("lst.pop()", 41), "lst.push(47)", ("lst.shift()", 47)),
        # After pop, the new last node has no next node.
        script(
            NEW_LIST,
            "lst.push(1)",
            "lst.push(2)",
            ("lst.pop()", 2),
            ("lst.shift()", 1),
            "lst.push(3)",
            ("lst.shift()", 3),
            ("len(lst)", 0),
        ),
        # After shift, the new first node has no previous node.
        script(
            NEW_LIST,
            "lst.push(1)",
            "lst.push(2)",
            ("lst.shift()", 1),
            "lst.delete(2)",
            "lst.push(3)",
            ("lst.shift()", 3),
            ("len(lst)", 0),
        ),
        # Deleting the last value moves the tail.
        script(
            NEW_LIST,
            "lst.push(1)",
            "lst.push(2)",
            "lst.delete(2)",
            "lst.push(3)",
            ("lst.pop()", 3),
            ("lst.pop()", 1),
        ),
    ],
    # The only product in the range is the palindrome.
    "palindrome-products": [
        script(
            f"result, factors = {function}(min_factor=11, max_factor=11)",
            ("result", 121),
            ("sorted({tuple(sorted(pair)) for pair in factors})", [[11, 11]]),
        )
        for function in ("smallest", "largest")
    ],
    # With 11 digits, the first one is checked before the area code.
    "phone-number": [
        {
            "script": [
                {
                    "run": "PhoneNumber('21234567890')",
                    "error": {"type": "ValueError", "message": "11 digits must start with 1"},
                }
            ]
        },
    ],
    # A low straight beats three of a kind, even three aces.
    "poker": [value(["3S 4D 2S 6D 5C"], hands=["AS AH AC 8D 4H", "3S 4D 2S 6D 5C"])],
    # The corners and edges of the board are valid squares.
    "queen-attack": [
        script(("Queen(0, 0).can_attack(Queen(7, 7))", True)),
        script(("Queen(0, 7).can_attack(Queen(7, 1))", False)),
    ],
    # A new user is saved, and can lend and borrow.
    "rest-api": [
        script(
            "import json",
            "api = RestAPI({'users': []})",
            *(f"api.post('/add', json.dumps({{'user': '{name}'}}))" for name in ("Adam", "Bob")),
            (
                "json.loads(api.get('/users', json.dumps({'users': ['Bob']})))",
                {"users": [{"name": "Bob", "owes": {}, "owed_by": {}, "balance": 0}]},
            ),
            (
                "json.loads(api.post('/iou', json.dumps({'lender': 'Adam', 'borrower': 'Bob', 'amount': 2.5})))",
                {
                    "users": [
                        {"name": "Adam", "owes": {}, "owed_by": {"Bob": 2.5}, "balance": 2.5},
                        {"name": "Bob", "owes": {"Adam": 2.5}, "owed_by": {}, "balance": -2.5},
                    ]
                },
            ),
        ),
    ],
    # The starter's default position and direction.
    "robot-simulator": [
        script("robot = Robot()", ("robot.coordinates", [0, 0]), ("robot.direction == NORTH", True)),
    ],
    # Every multiple of ten, and a remainder under ten after the hundreds.
    "say": [
        value("forty", number=40),
        value("fifty-one", number=51),
        value("sixty-two", number=62),
        value("seventy-three", number=73),
        value("eighty", number=80),
        value("eight hundred five", number=805),
    ],
    # The right child can be missing too.
    "zipper": [
        script(
            "tree = {'value': 1, 'left': {'value': 2, 'left': None, 'right': None}, 'right': None}",
            ("Zipper.from_tree(tree).right()", None),
        ),
    ],
}
