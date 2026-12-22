def dry_run(script):
    answer, figures = [], []
    for step in play(script, answer):
        cache = step.names["cache"]
        entries, node = [], cache._ends.newer
        while node is not cache._ends:
            entries.append(node)
            node = node.newer
        names = [entry.user for entry in entries]
        call = step.line.removeprefix("cache = ").removeprefix("cache.")
        user = call.split("'")[1] if "'" in call else None
        if call.startswith("put"):
            why = f"the cache is full, so {step.value} has to go: not used for the longest time" if step.value else "a new entry, at the newest end"
        elif call.startswith("get"):
            why = f"found, so {user} moves to the newest end" if step.value else f"{user} is not there any more"
        elif call.startswith("end"):
            why = f"take {user} out"
        else:
            why = f"room for {cache._capacity} sessions"
        notes = {i: e.session for i, e in enumerate(entries)}
        figures.append(draw.row(f"{call}: {why}", draw.cells(names, "blue", notes, green=[i for i, n in enumerate(names) if n == user]), joiner="⇄", result=f"returns {step.value}" if "=" not in step.line and not call.startswith("end") else ""))
    return answer, [
        draw.idea(
            "When the cache is full, the session that was not used for the **longest time** has to go. (LRU means *least recently used*.) So we need two things, both quickly: find a user, and know the order of use.",
            "A **dictionary** finds the user. A **doubly linked list** keeps the order: the oldest on the left, the newest on the right. A node can be taken out of its middle in one step, because it knows both neighbours.",
        ),
        draw.section(
            "1. Every use moves the entry to the newest end",
            draw.text("Pictures: the oldest is on the left, the newest on the right."),
            *figures,
            draw.legend(green="Used now", blue="Other sessions"),
            code=draw.block("def get(self, user):") + "\n\n" + draw.block("def put(self, user, session):"),
        ),
        draw.section(
            "2. Change the links",
            draw.text("To take an entry out, tie its neighbours to each other. To add one, tie it between the newest entry and `_ends`."),
            draw.text("`_ends` is an extra entry that closes the list to a ring. So every entry always has two neighbours, and there are no special cases for an empty list or for the ends."),
            code=draw.block("def _unlink(self, entry):") + "\n\n" + draw.block("def _link_as_newest(self, entry):"),
        ),
        draw.cost("O(1)", "Every call is one look into the dictionary and a few links, however large the cache is.", "O(n)", "`n` is the capacity. Each session has one entry in the dictionary and in the list."),
        draw.remember(
            "**LRU cache = dictionary + doubly linked list.** One to find, one for the order.",
            "**Reading is using:** `get` changes the order too.",
            "**In real code, use `OrderedDict`** with `move_to_end`. In an interview, you may be asked to build it.",
        ),
    ]
