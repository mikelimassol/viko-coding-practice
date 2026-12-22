def dry_run(words):
    answer = abbreviate(words)
    found = re.findall("[A-Z]+['a-z]*|['a-z]+", words)
    figures = [
        draw.row(
            f"Word {number}: {word}",
            draw.cells(word, "grey", blue=[0]),
            result=f"{word[0]!r}.upper() = {word[0].upper()!r}, so far {''.join(w[0].upper() for w in found[:number])!r}",
        )
        for number, word in enumerate(found, start=1)
    ]
    return answer, [
        draw.idea(
            "An acronym is made of the first letter of every word, written as a capital. So there are two jobs: **find the words**, then take a letter from each.",
            "The words are found with a **regular expression**, a small language for describing text. `re.findall` returns every piece of the text that fits the pattern.",
        ),
        draw.section(
            "1. Read the pattern",
            draw.table(
                ["Part", "Meaning"],
                [
                    ["[A-Z]+", "one or more capital letters"],
                    ["['a-z]*", "then any number of small letters or apostrophes"],
                    ["|", "or"],
                    ["['a-z]+", "a word of small letters only"],
                ],
            ),
            draw.text("Spaces, hyphens and other signs fit neither part, so they separate the words. The apostrophe is allowed, so that a word like `it's` stays in one piece."),
            draw.row("The words that were found", draw.cells(found, "green")),
            code='regex = "[A-Z]+[\'a-z]*|[\'a-z]+"',
        ),
        draw.section(
            "2. Take the first letter of each word",
            *figures,
            draw.legend(blue="Taken", grey="Left out"),
            code="return ''.join(word[0].upper() for word in re.findall(regex, words))",
        ),
        draw.section("3. The answer", draw.code(f"return {answer!r}")),
        draw.cost("O(n)", "`n` is the length of the text. The pattern reads it once, and then each word gives one letter.", "O(n)", "`findall` makes a list with all the words."),
        draw.remember(
            "**Find the words first,** then the letters. Two small steps are easier than one clever one.",
            "**`split()` is not enough** when words are joined by hyphens or other signs.",
            "**`word[0]`** is the first letter, because positions count from 0.",
        ),
    ]
