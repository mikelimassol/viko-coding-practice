def dry_run(words):
    rows, edges, wrong = [], [], False
    for word, following in pairwise(words):
        pair = next(((a, b) for a, b in zip(word, following, strict=False) if a != b), None)
        if pair:
            rows.append([f"{word}, {following}", f"{pair[0]} and {pair[1]}", f"{pair[0]} comes before {pair[1]}"])
            if pair not in edges:
                edges.append(pair)
        elif len(word) > len(following):
            wrong = True
            rows.append([f"{word}, {following}", "none", f"{word} is longer, so it may not come first"])
        else:
            rows.append([f"{word}, {following}", "none", "says nothing"])
    letters = sorted({letter for word in words for letter in word})
    answer, notes = trace(
        lambda: infer_sort_order(words),
        "letter = heapq.heappop(ready)",
        see=lambda now: (sorted(now.ready), list(now.order), dict(now.earlier)),
    )

    def picture(label, ready, order, earlier, now=None):
        return draw_graph(
            label,
            {letter: draw.cell(letter, "amber" if letter == now else "green" if letter in order else "blue" if letter in ready else "grey", note="done" if letter in order or letter == now else f"{earlier[letter]} before") for letter in letters},
            [draw_edge(a, b, arrow=True) for a, b in edges],
        )

    sections = [
        draw.idea(
            "In a dictionary, two neighbouring words are ordered by the **first letter that differs**. From `ca` before `cb` follows: `a` comes before `b`. The letters behind the first difference say nothing.",
            "So each pair of neighbours gives at most one rule, *this letter before that one*. Then we need an order that follows all the rules. That is a **topological sort**: take a letter that has nothing left before it, cross it off, and go on.",
        ),
        draw.section(
            "1. Compare the neighbours",
            draw.table(["Words", "First difference", "Rule"], rows),
            *([draw.text("In a dictionary, the shorter word comes first if everything else is the same. So this list can't be sorted, in any order of letters."), draw.code("return None")] if wrong else []),
            code=draw.block("for word, following in pairwise(words):"),
        ),
    ]
    if not wrong:
        figures = [picture(f"Nothing left before: {', '.join(ready)}. Take {ready[0]}", ready, order, earlier, ready[0]) for ready, order, earlier in notes]
        sections += [
            draw.section(
                "2. Take the letters one by one",
                *figures,
                draw.legend(amber="Taken now", green="Done", blue="Can come next", grey="Has to wait"),
                draw.text("An arrow leads from a letter to one that comes later. If several letters could come next, the heap gives the first one in the alphabet."),
                code=draw.block("while ready:"),
            ),
            draw.section(
                "3. The answer",
                draw.text("All the letters are in the order. If the rules went round in a circle, such as a before b and b before a, some would be missing, and the answer would be `None`."),
                draw.code(f"return {answer!r}"),
                code='return "".join(order) if len(order) == len(later) else None',
            ),
        ]
    return answer, [
        *sections,
        draw.cost("O(n)", "`n` is the number of letters in all the words together. Each is looked at once or twice. Sorting the few different letters hardly counts.", "O(k²)", "`k` is the number of different letters. There can be a rule for every pair of them."),
        draw.remember(
            "**Rules like *this before that* → topological sort.**",
            "**Only the first difference counts.**",
            "**Two traps:** a longer word before its own beginning, and rules that go round in a circle.",
        ),
    ]
