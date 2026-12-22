def dry_run(tag, words):
    answer, notes = trace(lambda: split_hashtag(tag, words), "if best[0] is None:", see=lambda now: list(now.best))
    best = notes[0]
    known = set(words)
    rows = []
    for start in reversed(range(len(tag))):
        options = []
        for end in range(start + 1, len(tag) + 1):
            word = tag[start:end]
            if word in known:
                options.append(f"{word}: " + (f"1 + {best[end][0]} = {best[end][0] + 1}" if best[end] is not None else f"{tag[end:]} can't be split"))
        if options:
            rows.append([start, tag[start:], ", ".join(options), "–" if best[start] is None else f"{best[start][1]}, {best[start][0]} word{'s' if best[start][0] > 1 else ''}"])
    colours, cells, places = ["green", "blue"], [], 0
    for number, word in enumerate(answer):
        cells += [draw.cell(letter, colours[number % 2]) for letter in word]
    return answer, [
        draw.idea(
            "Where should the tag be cut? The first word can have several lengths, and each leaves another rest. Many ways lead to the **same rest**, so it would be a waste to split it again each time.",
            "So start **from the back**. For each place, work out the best way to split the text from there to the end, and write it down. When we come to an earlier place, the results for all the rests are there already. This is **dynamic programming**.",
        ),
        draw.section(
            "1. From the back to the front",
            draw.row("tag", draw.cells(tag, "plain", {i: str(i) for i in range(len(tag))})),
            draw.table(["Start", "Text from here", "First words that fit", "Best"], rows),
            draw.text("At all the other places, no word begins. The empty rest at the end needs 0 words. The fewest words win, and at the same number the first word in the alphabet."),
            code=draw.block("for start in reversed(range(len(tag))):"),
        ),
        draw.section(
            "2. Read the words from the front",
            draw.row("The split", cells),
            draw.text(f"`best[0]` names the first word. Behind it, `best` names the next one, and so on. That gives {len(answer)} words."),
            draw.code(f"return {answer}"),
            code=draw.block("while start < len(tag):"),
        ),
        draw.cost("O(n × L²)", "`n` is the length of the tag and `L` that of the longest word. From each place, there are at most `L` words to try, and cutting one out takes up to `L` steps.", "O(n)", "One result for each place. The set of words comes on top."),
        draw.remember(
            "**Cut a text into known words → dynamic programming** over the places.",
            "**Solve each rest once.** Without that, the number of ways explodes.",
            "**Note the first word too,** and the split can be read off at the end.",
        ),
    ]
