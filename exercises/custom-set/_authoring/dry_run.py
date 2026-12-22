def dry_run(script):
    answer, figures = [], []
    for step in play(script, answer):
        sets = {name: value for name, value in step.names.items() if isinstance(value, CustomSet)}
    question = script[-1]["run"]
    shown = [draw.row(name, draw.cells(value.elements, "blue")) for name, value in sets.items()]

    def compare(one, two, wanted, label):
        """Go through the first set, and mark who is (or isn't) in the second."""
        return draw.row(label, [draw.cell(x, "green" if (x in two) == wanted else "red", note="in both" if x in two else "only here") for x in one])

    names = list(sets)
    if "isempty" in question:
        method, why = "def isempty(self):", "In Python, `not` on a list is true when the list has no items. This list has one item, so the set is not empty."
    elif " in " in question:
        method, why = "def __contains__(self, element):", "Python calls `__contains__` when you write `1 in sut`. It looks for the element in the list."
    elif "issubset" in question:
        method, why = "def issubset(self, other):", "Every element of the first set has to be in the second. `all` stops at the first one that isn't."
        shown.append(compare(sets["set1"], sets["set2"], True, "Is each element of set1 in set2?"))
    elif "isdisjoint" in question:
        method, why = "def isdisjoint(self, other):", "Disjoint means that they share nothing. One shared element is enough to say no."
        shown.append(compare(sets["set1"], sets["set2"], False, "Is each element of set1 missing from set2?"))
    elif "intersection" in question:
        method, why = "def intersection(self, other):", "Keep only the elements that are in both sets."
        shown.append(compare(sets["set1"], sets["set2"], True, "Go through set1 and keep what is in set2"))
        shown.append(draw.row("Result", draw.cells(sets["set1"].intersection(sets["set2"]), "green")))
    elif " - " in question:
        method, why = "def __sub__(self, other):", "Python calls `__sub__` for the minus sign. Keep the elements that are **not** in the other set."
        shown.append(compare(sets["set1"], sets["set2"], False, "Go through set1 and keep what is not in set2"))
        shown.append(draw.row("Result", draw.cells(sets["set1"] - sets["set2"], "green")))
    elif " + " in question:
        method, why = "def __add__(self, other):", "Python calls `__add__` for the plus sign. Start with a copy of the first set and `add` the rest. `add` ignores what is already there."
        shown.append(draw.row("Result", draw.cells(sets["set1"] + sets["set2"], "green")))
    else:
        method, why = "def add(self, element):", "`add` looks first whether the element is there already, because a set never holds anything twice. 3 was new, so it went to the end of the list."
    parts = [draw.section("1. Do the work", *shown, draw.text(why), code=draw.block(method))]
    if "==" in question:
        parts.append(
            draw.section(
                "2. Compare the sets",
                draw.text("Python calls `__eq__` for `==`. The order of the elements must not matter, so the lists can't be compared directly. Instead: each set has to be a subset of the other."),
                code=draw.block("def __eq__(self, other):"),
            )
        )
    return answer, [
        draw.idea(
            "A **set** is a collection without order and without repeats. This version keeps its elements in a normal list and takes care of the rules itself.",
            "Methods with two underscores on both sides, such as `__contains__`, connect a class to Python's own signs: `in`, `==`, `+` and `-`.",
        ),
        *parts,
        draw.section(f"{len(parts) + 1}. The answer", draw.code(f"{question} is {answer[-1]}")),
        draw.cost(
            "O(n × m)" if any(w in question for w in ("set1", "==")) else "O(n)",
            "`n` and `m` are the sizes of the two sets. For each element of one, the list of the other is searched from the start." if any(w in question for w in ("set1", "==")) else "`n` is the size of the set. Searching a list means looking at one element after another (`isempty` needs only one look).",
            "O(n)",
            "The elements are kept in a list. Python's real `set` uses a hash table instead, which finds an element in about one step.",
        ),
        draw.remember(
            "**Check before you add,** and nothing is ever in the set twice.",
            "**Two sets are equal** if each is a subset of the other.",
            "**The special methods** let you use `in`, `==`, `+` and `-` with your own class.",
        ),
    ]
