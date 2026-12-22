def dry_run(string=None, phrase=None):
    text = phrase if string is None else string
    answer = is_isogram(text)

    def picture(value):
        letters = [c.lower() for c in value if c.isalpha()]
        repeats = [i for i, c in enumerate(letters) if letters.count(c) > 1]
        unique = list(dict.fromkeys(letters))
        return [
            draw.row("The letters, in small letters", draw.cells(letters, "green", red=repeats)),
            draw.row("As a set, each one is there once", draw.cells(unique, "blue"), result=f"{len(unique)} in the set, {len(letters)} letters: " + ("the same, so nothing repeats" if len(unique) == len(letters) else "fewer, so something repeats")),
        ]

    own = "Alp-horn oak"
    return answer, [
        draw.idea(
            "An isogram is a text in which no letter comes twice. A **set** never holds anything twice. So put all the letters into a set: if it is smaller than the number of letters, some letter was repeated.",
        ),
        draw.section(
            "1. Keep only the letters",
            draw.text("`isalpha()` is true for letters only, so spaces and hyphens may repeat. `lower()` makes A and a the same letter."),
            code="characters_lower = [char.lower() for char in string if char.isalpha()]",
        ),
        draw.section(
            "2. Compare the two sizes",
            *(picture(text) if text else [draw.text("The text is empty: 0 letters and a set of size 0. The sizes are the same, so an empty text is an isogram.")]),
            draw.code(f"return {answer}"),
            draw.text(f"For comparison, here is a text of our own with repeats, `{own}`:"),
            *picture(own),
            draw.legend(green="Only once", red="Repeated", blue="In the set"),
            code="return len(set(characters_lower)) == len(characters_lower)",
        ),
        draw.cost("O(n)", "`n` is the length of the text. Each letter is looked at once and put into the set, which takes about one step.", "O(n)", "The list of letters is a copy of the text. The set itself has at most 26 letters."),
        draw.remember(
            "**Any repeats? Compare `len(set(x))` with `len(x)`.**",
            "**Clean the text first:** only letters, all small.",
        ),
    ]
