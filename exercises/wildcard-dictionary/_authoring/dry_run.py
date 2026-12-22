def dry_run(script):
    answer, looks, words = [], [], None
    adds = []

    def trie(label, root, now=(), ends=True):
        return draw_branches(
            label,
            ("start", root),
            lambda item: list(item[1].following.items()),
            lambda item: draw.cell(item[0], "green" if any(item[1] is node for node in now) else "grey", note="word" if item[1].is_word else ""),
        )

    for step in play(script, answer):
        words = step.names["words"]
        call = step.line.removeprefix("words.")
        if call.startswith("add"):
            adds.append(call.split("'")[1])
        if not call.startswith("count"):
            continue
        pattern = call.split("'")[1]
        looks.append(draw.text(f"**{call}**"))
        looks.append(trie("Begin at the start", words._root, [words._root]))
        places = [words._root]
        for number, character in enumerate(pattern, start=1):
            _, notes = trace(lambda: words.count(pattern[:number]), "return sum(node.is_word for node in nodes)", see=lambda now: list(now.nodes) if now.function == "count" else None)
            places = notes[0]
            what = "a dot fits every letter, so take all the ways on" if character == "." else f"only the ways with {character!r}"
            looks.append(trie(f"{character!r}: {what}", words._root, places))
        ends = [node.is_word for node in places]
        looks.append(draw.code(f"places where a word ends: {sum(ends)} of {len(ends)}, so return {step.value}"))
    return answer, [
        draw.idea(
            "Put the words into a **trie**: a tree in which each step down is one more letter. Words with the same start share the way.",
            "A pattern is followed letter by letter. The difficulty is the dot, which fits **any** letter. So don't follow one way, but keep a list with **all the places** that fit so far. A letter keeps few of them, a dot opens up all the ways on.",
        ),
        draw.section(
            "1. Add the words",
            trie("The dictionary: " + ", ".join(dict.fromkeys(adds)), words._root),
            draw.text("*word* marks the places where a word ends. It is needed because a word can be the start of a longer one." + (" Adding a word twice changes nothing: the way is there already." if len(set(adds)) < len(adds) else "")),
            code=draw.block("def add(self, word):"),
        ),
        draw.section(
            "2. Count the words that fit",
            *looks,
            draw.legend(green="Fits so far", grey="Other letters"),
            code=draw.block("def count(self, pattern):"),
        ),
        draw.cost("O(L)", "`L` is the length of the word or the pattern, for a pattern without dots. Each dot can open up to 26 ways, so with many dots, a large part of the tree may have to be visited.", "O(total)", "`total` is the number of letters in all the words."),
        draw.remember(
            "**Wildcards in a trie → keep all the places that fit.**",
            "**Mark where a word ends.** Reaching a node only means that some word starts like this.",
            "**`sum` of `True` and `False`** counts how often something is true.",
        ),
    ]
