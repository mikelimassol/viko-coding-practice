def dry_run(sentence):
    answer = is_pangram(sentence)
    alphabet = [chr(code) for code in range(ord("a"), ord("z") + 1)]

    def picture(text):
        lower = text.lower()
        missing = [i for i, c in enumerate(alphabet) if c not in lower]
        stop = missing[0] if missing else 26
        return draw.row(
            f"Is each letter in {text!r}?",
            draw.cells(alphabet, "grey", green=range(stop), red=missing[:1]),
            result=f"{alphabet[stop]} is missing: stop, the answer is False" if missing else "all 26 are there: True",
        )

    own = "a bad cab"
    return answer, [
        draw.idea(
            "A pangram uses every letter of the alphabet at least once. Don't go through the sentence. Go through the **alphabet**, and ask for each letter whether the sentence has it.",
            "`all(...)` is true if every answer is yes. It stops at the first no, because then the result is certain.",
        ),
        draw.section(
            "1. Ask for every letter",
            picture(sentence),
            draw.code(f"return {answer}"),
            draw.text("An example of our own, which gets a little further before it fails:" if not sentence else "For comparison, a sentence of our own that is not a pangram:"),
            picture(own),
            draw.legend(green="Found", red="Missing", grey="Not checked any more"),
            code="return all(char in sentence.lower() for char in ascii_lowercase)",
        ),
        draw.cost("O(n)", "`n` is the length of the sentence. In the worst case it is searched 26 times, and 26 is a constant.", "O(n)", "`lower()` makes a copy of the sentence. The code makes it again for each letter; once before the loop would be enough."),
        draw.remember(
            "**Loop over what must be there,** not over what you were given.",
            "**`all` stops early** at the first `False`.",
            "**`lower()` first,** so that capitals count too.",
        ),
    ]
