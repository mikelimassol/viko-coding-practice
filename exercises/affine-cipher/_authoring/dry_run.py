def dry_run(function, text, a, b):
    answer = encode(text, a, b) if function == "encode" else decode(text, a, b)
    letters = [letter for letter in text.lower() if letter.isalnum()]
    inverse = mod_inverse(a, ALPHABET)
    rows = []
    for letter in letters:
        number = ord(letter) - 97
        if function == "encode":
            value = a * number + b
            rows.append([letter, number, f"{a} × {number} + {b} = {value}", value % 26, chr(value % 26 + 97)])
        else:
            value = inverse * (number - b)
            rows.append([letter, number, f"{inverse} × ({number} - {b}) = {value}", value % 26, chr(value % 26 + 97)])
    if function == "encode":
        work = draw.section(
            "1. Letter by letter",
            draw.table(["Letter", "Number", "Formula", "Rest of 26", "New letter"], rows),
            draw.text("`%` gives the rest of a division. It makes the numbers go round: after 25 comes 0 again, so after z comes a."),
            code="new = (a_key * origin + b_key) % ALPHABET",
        )
        end = draw.section("2. The answer", draw.text("At the end, the letters are put into groups of 5." + (" There are fewer than 5 here." if len(letters) <= 5 else "")), draw.code(f"return {answer!r}"), code="return ' '.join([cipher[idx:idx + BLOCK_SIZE]")
        first = []
    else:
        first = [
            draw.section(
                "1. Find the number that undoes the multiplication",
                draw.text(f"We look for a number that gives the rest 1 when it is multiplied by {a}: {a} × {inverse} = {a * inverse}, and {a * inverse} % 26 = 1. So {inverse} it is. It is called the **modular inverse**."),
                code=draw.block("for idx in range(1, alphabet):"),
            )
        ]
        work = draw.section(
            "2. Letter by letter, backwards",
            draw.table(["Letter", "Number", "Formula", "Rest of 26", "New letter"], rows),
            draw.text("First take b away, then undo the multiplication. In Python, the rest is never negative here, so letters before a come out right too."),
            code="new = (inverse * (origin - b_key)) % ALPHABET",
        )
        end = draw.section("3. The answer", draw.text("Spaces are left out."), draw.code(f"return {answer!r}"), code="return translate(ciphered, a, b, 1)")
    return answer, [
        draw.idea(
            "Each letter gets a number: a = 0, b = 1, up to z = 25. To encode, multiply it by a, add b, and take the **rest of a division by 26**, so that it is a letter again.",
            "To decode, do the same backwards. Dividing by a doesn't work with rests, so we need a number that **undoes the multiplication**. It only exists if a and 26 have no common divisor. That is why the code refuses values such as 2 or 13.",
        ),
        *first,
        work,
        end,
        draw.cost("O(n)", "`n` is the length of the text. Each letter needs one small calculation. Looking for the inverse takes at most 25 tries.", "O(n)", "The new text."),
        draw.remember(
            "**Going round in a circle → `%`.**",
            "**`ord` and `chr`** turn a letter into a number and back.",
            "**Undo the steps in reverse order.** The last one comes first.",
        ),
    ]
