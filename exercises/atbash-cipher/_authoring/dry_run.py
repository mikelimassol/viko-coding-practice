def dry_run(function, text):
    answer = encode(text) if function == "encode" else decode(text)
    letters = "".join(c for c in text if c.isalnum()).lower()
    changed = letters.translate(trtbl)
    last = []
    if function == "encode":
        groups = [changed[i : i + 5] for i in range(0, len(changed), 5)]
        last.append(
            draw.section(
                "3. Put a space after every five letters",
                draw.text("That hides where the words begin and end." + (" Here everything fits in one group." if len(groups) == 1 else "")),
                draw.row("Groups", draw.cells(groups, "green")),
                draw.code(f"return {answer!r}"),
                code=draw.block("return ' '.join(cipher[idx:idx + BLOCK_SIZE]"),
            )
        )
    else:
        last.append(draw.section("3. The answer", draw.text("The spaces are gone, and nothing says where they were in the original, so decoding gives one long word."), draw.code(f"return {answer!r}")))
    return answer, [
        draw.idea(
            "This cipher turns the alphabet around: a becomes z, b becomes y, c becomes x, and so on. Doing it **twice brings the letter back**, so encoding and decoding use the same table.",
            "`str.maketrans` builds the table, a dictionary from each letter to its partner, and `translate` replaces all the letters at once.",
        ),
        draw.section(
            "1. The table",
            draw.table(["Letter", "Partner"], [["a b c d e … v w x y z", "z y x w v … e d c b a"]]),
            draw.text("`ascii_lowercase` is the alphabet as text, and `[::-1]` turns a text around."),
            code="trtbl = str.maketrans(ascii_lowercase, ascii_lowercase[::-1])",
        ),
        draw.section(
            "2. Clean up, then replace every letter",
            draw.text("`isalnum()` is true for letters and digits, so spaces and punctuation fall out here. Digits are not in the table and stay as they are."),
            draw.row("Letters", draw.cells(letters, "blue")),
            draw.row("Their partners", draw.cells(changed, "green")),
            code=draw.block("def base_trans(text):"),
        ),
        *last,
        draw.cost("O(n)", "`n` is the length of the text. It is read a few times from start to end, and each letter is one lookup in the table.", "O(n)", "Strings can't be changed in Python, so every step makes a new one."),
        draw.remember(
            "**The same function works in both directions,** because the swap undoes itself.",
            "**`maketrans` and `translate`** are the easy way to replace letters by a fixed table.",
            "**Steps of 5:** `range(0, n, 5)` gives the start of each group.",
        ),
    ]
