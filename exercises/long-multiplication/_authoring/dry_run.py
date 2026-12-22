def dry_run(first, second, digits):
    answer, notes = trace(
        lambda: long_multiplication(first, second, digits),
        "places[i + j] = carry % base",
        "return \"\".join(digits[value] for value in reversed(places))",
        see=lambda now: (now.i, now.j, now.digit, now.other, now.carry, list(now.places)) if now.function == "long_multiplication" else None,
    )
    notes = [note for note in notes if note]
    base = len(digits)
    worth = {digit: value for value, digit in enumerate(digits)}
    figures, rows = [], []
    for number, (i, j, digit, other, total, places) in enumerate(notes[:-1]):
        if j == 0:
            rows, carry = [], 0
        product = worth[digit] * worth[other]
        rows.append([f"{digit} × {other} = {worth[digit]} × {worth[other]} = {product}", f"{places[i + j]} + {product} + {carry} = {total}", f"place {i + j}", total % base, total // base])
        carry = total // base
        if j == len(second) - 1:
            after = list(places)
            after[i + j] = total % base
            after[i + len(second)] = carry
            figures.append(draw.table([f"Times {digit}", "There + product + carried", "Where", "Write", "Carry"], rows))
            figures.append(draw.row(f"places, after the {digit}", draw.cells(after[::-1], "blue", {len(after) - 1 - at: f"place {at}" for at in range(len(after))})))
    return answer, [
        draw.idea(
            "This is multiplication as in school: each digit with each digit, and then everything is added up. We may not simply turn the text into a number, so we work with single digits.",
            "Where does a product belong? Count the places from the **right**, starting with 0. The product of the digits in the places i and j belongs to the place **i + j**. Tens times ones gives tens. If a place gets too large, the rest stays and the other part is **carried** to the next place.",
        ),
        draw.section(
            "1. What each digit is worth",
            draw.row(f"Base {base}", draw.cells(digits, "blue", {i: str(i) for i in range(base)})),
            draw.text("The value stands below each digit. The number of different digits is the base."),
            code='worth = {digit: value for value, digit in enumerate(digits)}',
        ),
        draw.section(
            "2. Digit by digit, from the right",
            *figures,
            draw.text("The pictures show the highest place on the left, as we write numbers. In the code, the list begins with place 0."),
            code=draw.block("for i, digit in enumerate(reversed(first)):"),
        ),
        draw.section(
            "3. The answer",
            draw.text("Zeros at the front are removed, but one digit always stays. Then the values become digits again."),
            draw.code(f"return {answer!r}"),
            code=draw.block("while len(places) > 1 and places[-1] == 0:", 'return "".join(digits[value] for value in reversed(places))'),
        ),
        draw.cost("O(n × m)", "`n` and `m` are the numbers of digits. Each digit is multiplied by each.", "O(n + m)", "A product has at most as many digits as both numbers together."),
        draw.remember(
            "**Place i times place j → place i + j.**",
            "**Lowest place first in the list,** then index and place are the same.",
            "**Think of 0:** 12 × 0 must give one 0, not two and not none.",
        ),
    ]
