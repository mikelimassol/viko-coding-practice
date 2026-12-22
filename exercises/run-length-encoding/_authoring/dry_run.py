import re


def dry_run(function, string):
    answer = encode(string) if function == "encode" else decode(string)
    tones = ["blue", "green", "amber"]
    if function == "encode":
        groups = [(key, len(list(group))) for key, group in groupby(string)]
        cells = [draw.cell(key, tones[i % 3]) for i, (key, size) in enumerate(groups) for _ in range(size)]
        part = draw.section(
            "1. Write each group as a number and a letter",
            draw.row("Neighbours that are equal form a group", cells),
            draw.table(["Group", "Size", "Written as"], [[key * size, size, key if size == 1 else f"{size}{key}"] for key, size in groups]),
            draw.text("A group of one is written without a number, because `1X` would be longer than `X`."),
            draw.code(f"return {answer!r}"),
            code=draw.block("def encode(string):"),
        )
    else:
        found = re.findall(r"(\d+)(\D)", string)
        part = draw.section(
            "1. Replace every number and letter",
            draw.table(["Part of the pattern", "Meaning"], [[r"(\d+)", "one or more digits: group 1"], [r"(\D)", "one character that is not a digit: group 2"]]),
            draw.text("`sub` finds each place that fits, calls the small `lambda` function, and puts its result there. A letter times a number repeats the letter."),
            draw.table(["Found", "group(1)", "group(2)", "Becomes"], [[count + letter, count, letter, letter * int(count)] for count, letter in found]),
            draw.row("The result", [draw.cell(letter, tones[i % 3]) for i, (count, letter) in enumerate(found) for _ in range(int(count))]),
            draw.text("A letter without a number doesn't fit the pattern, so it simply stays as it is."),
            draw.code(f"return {answer!r}"),
            code=draw.block("def decode(string):"),
        )
    return answer, [
        draw.idea(
            "Text with many repeats gets shorter if you write *how often* instead of repeating: `BBB` becomes `3B`. To encode, find the groups of equal neighbours. To decode, read number and letter, and repeat.",
            "`groupby` does the first part: it cuts a text wherever the character changes." if function == "encode" else "A **regular expression**, a pattern for text, finds each number with its letter.",
        ),
        part,
        draw.cost("O(n)", "`n` is the length of the text that is read or written, whichever is longer. Every character is handled once.", "O(n)", "The result is a new text."),
        draw.remember(
            "**Groups of equal neighbours: `itertools.groupby`.** Equal letters further away form a new group.",
            "**Leave out the 1,** and remember that when you decode.",
            r"**`\d+`, not `\d`:** a number can have more than one digit, as in `12A`.",
        ),
    ]
