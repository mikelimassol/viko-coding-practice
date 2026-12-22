def dry_run(text, key):
    def table(message, shift):
        rows = []
        for sign in message:
            alphabet = ascii_lowercase if sign in ascii_lowercase else ascii_uppercase if sign in ascii_uppercase else ""
            if not alphabet:
                rows.append([repr(sign), "–", "no letter, so it stays", sign])
                continue
            at = alphabet.index(sign)
            total = at + shift
            rows.append([repr(sign), at, f"{at} + {shift} = {total}" + (f", minus 26 is {total % 26}" if total > 25 else ""), alphabet[total % 26]])
        return draw.table(["Sign", "Position", "Moved", "New"], rows)

    answer = rotate(text, key)
    own, shift = "Yes, 2!", 4
    return answer, [
        draw.idea(
            f"Every letter moves a fixed number of places through the alphabet. After z, it goes on with a. This is the oldest secret writing there is, the **Caesar cipher**.",
            "So find the position of the letter, add the key, and take the **rest of a division by 26**. The rest makes it go round. Small letters stay small and large ones large, because each has an alphabet of its own. Everything else is not changed.",
        ),
        draw.section("1. This sample", table(text, key), draw.code(f"return {answer!r}"), code="char = ascii_lowercase[(ascii_lowercase.index(char) + key) % ALPHA_LEN]"),
        draw.section(
            f"2. A longer example of our own: {own!r} with the key {shift}",
            table(own, shift),
            draw.code(f"return {rotate(own, shift)!r}"),
            code=draw.block("elif char in ascii_uppercase:", "coded_message += char"),
        ),
        draw.cost("O(n)", "`n` is the length of the text. For each sign, at most 26 letters are looked at, and that number never changes.", "O(n)", "The new text."),
        draw.remember(
            "**Going round → `% 26`.**",
            "**To decode, use 26 minus the key.** Then every letter has gone round once.",
            "**For long texts, collect the letters in a list and `join` them.** Adding to a string again and again can copy it each time.",
        ),
    ]
