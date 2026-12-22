def dry_run(sentence):
    answer = count_words(sentence)

    def picture(text):
        found = [word.group(0) for word in WORDS.finditer(text.lower())]
        counts, figures = {}, []
        for i, word in enumerate(found):
            counts[word] = counts.get(word, 0) + 1
            figures.append(draw.row(f"{word}: {'new, so it starts at 1' if counts[word] == 1 else f'seen before, now {counts[word]}'}", draw.cells(found, "grey", blue=range(i), green=[i])))
        return figures, counts

    figures, counts = picture(sentence)
    own = "\"Don't stop!\" Joe can't stop, don't."
    own_figures, own_counts = picture(own)
    return answer, [
        draw.idea(
            "Two steps: find the words, then count them. The words are found with a **regular expression**, a pattern for text. A `Counter` is a dictionary made for counting: it starts every new key at 0.",
        ),
        draw.section(
            "1. What counts as a word",
            draw.table(["Part of the pattern", "Meaning"], [["[a-z0-9]+", "one or more letters or digits"], ["(['][a-z]+)?", "maybe an apostrophe with letters after it, as in don't"]]),
            draw.text("Everything else, such as commas, quotes and spaces, is left out."),
            code="WORDS = re.compile(\"[a-z0-9]+(['][a-z]+)?\")",
        ),
        draw.section(
            "2. Count the words",
            *figures,
            draw.code(f"return {dict(answer)}"),
            draw.text(f"A harder sentence of our own: `{own}`"),
            *own_figures,
            draw.code(f"{own_counts}"),
            draw.legend(green="Counted now", blue="Counted before", grey="Still to come"),
            draw.text("`lower()` first, so that *Stop* and *stop* are the same word."),
            code=draw.block("def count_words(text):"),
        ),
        draw.cost("O(n)", "`n` is the length of the text. It is read once, and adding 1 to a count takes about one step.", "O(n)", "If every word is different, the counter holds all of them."),
        draw.remember(
            "**Counting things? `Counter`.**",
            "**Say what a word is, not what separates words.** There are too many separators to list them all.",
            "**An apostrophe inside a word belongs to it,** quotes around a word don't.",
        ),
    ]
