def dry_run(script):
    answer, figures, looks = [], [], []

    def trie(label, root, path, notes=True):
        """Draw the letters as a tree, with the way along `path` in green."""
        way, node = [root], root
        for letter in path:
            node = node.following.get(letter)
            if node is None:
                break
            way.append(node)
        return draw_branches(
            label,
            ("start", root),
            lambda item: list(item[1].following.items()),
            lambda item: draw.cell(item[0], "green" if item[1] in way else "grey", note=", ".join(item[1].best) if item[1] in way and notes else ""),
        )

    for step in play(script, answer):
        index = step.names["index"]
        call = step.line.removeprefix("index.")
        text = call.split("'")[1] if "'" in call else ""
        if call.startswith("record"):
            figures.append(trie(f"{call}: walk along the letters, and note the best searches at each one", index._root, text))
        elif call.startswith("suggest"):
            looks.append(trie(f"{call}: walk along {' → '.join(text)}, and read what is noted there", index._root, text))
            looks.append(draw.code(f"return {step.value}"))
    return answer, [
        draw.idea(
            "All searches that start with the same letters can share them. That is a **trie**, also called a prefix tree: each step down is one more letter, so `park` and `paris` share the way `p → a → r`.",
            "While we type, the answer has to come at once. So the work is done earlier: each node **keeps the best three searches** that pass through it. A suggestion then only walks to its node and reads them.",
        ),
        draw.section(
            "1. Record the searches",
            *figures,
            draw.legend(green="The letters of this search", grey="Other letters"),
            draw.text("Under each green box are its best searches: the most frequent first, and with the same number, by the alphabet. Counts only go up, so only the search recorded now can move up into the best three."),
            code=draw.block("def record(self, search):") + "\n...\n" + draw.block("def _update_best(self, node, search):"),
        ),
        draw.section("2. Suggest", *looks, draw.text("If a letter is missing on the way, no search starts like this, and the answer is empty."), code=draw.block("def suggest(self, prefix):")),
        draw.cost("O(L)", "`L` is the length of the text. Both calls take one step for each letter, and sorting at most four searches always takes the same time. The number of searches doesn't matter.", "O(total)", "`total` is the number of letters in all the searches. In the worst case, none of them are shared."),
        draw.remember(
            "**Words that start with … → trie.**",
            "**Do the work when saving,** if reading has to be fast.",
            "**A trie in Python** is a node with a dictionary: letter → next node. `setdefault` adds a missing one.",
        ),
    ]
