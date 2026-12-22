def dry_run(tickets, first):
    answer, steps = trace(lambda: missing_ticket_number(tickets, first), "bit = both & -both", "return sorted([one, one ^ both])")
    both, bit, one = steps[0].both, steps[1].bit, steps[1].one
    sold = list(range(first, first + len(tickets) + 2))
    width = max(sold).bit_length()

    def binary(n):
        return format(n, f"0{width}b")

    def group(wanted):
        return [n for n in sold if bool(n & bit) == wanted]

    pictures = []
    for wanted in (True, False):
        members = group(wanted)
        missing = next(n for n in members if n in answer)
        pictures.append(draw.row(f"The digit is {int(wanted)}: every number twice, only {missing} once", [draw.cell(n, "green" if n == missing else "grey", note=binary(n)) for n in members], result=f"XOR of all = {missing}"))
    return answer, [
        draw.idea(
            "Two numbers are missing, and we may not store a list of all the others. The tool is **XOR** (`^`). It compares two numbers digit by digit in binary, and gives a 1 where they differ.",
            "Two facts make it useful: a number XOR itself is 0, and the order doesn't matter. So everything that comes up **twice disappears**.",
            "XOR all the sold numbers with all the tickets handed in. Each ticket comes up twice and disappears. What is left is *the two missing numbers XORed together*. Then we still have to pull them apart.",
        ),
        draw.section(
            "1. Let everything that comes twice disappear",
            draw.row("Sold", [draw.cell(n, "green" if n in answer else "grey", note=binary(n)) for n in sold]),
            draw.row("Handed in", [draw.cell(n, "grey", note=binary(n)) for n in tickets]) if tickets else draw.text("No tickets were handed in, so nothing disappears."),
            draw.legend(green="Missing", grey="Comes up twice and disappears"),
            draw.code(f"both = {answer[0]} ^ {answer[1]} = {binary(answer[0])} ^ {binary(answer[1])} = {binary(both)}"),
            code=draw.block("both = 0", "both ^= number"),
        ),
        draw.section(
            "2. Pull the two apart",
            draw.text(f"A 1 in `both` is a digit where the two numbers **differ**. `both & -both` keeps only the last 1: here `{binary(bit)}`. That digit splits all the numbers into two groups, with one missing number in each."),
            *pictures,
            draw.text(f"The code needs only the first group: `one` = {one}. The other number is `one ^ both` = {one ^ both}."),
            draw.code(f"return {answer}"),
            code=draw.block("bit = both & -both", "return sorted([one, one ^ both])"),
        ),
        draw.cost("O(n)", "`n` is the number of tickets. They are read twice.", "O(1)", "There are three numbers, however many tickets there are. A set of all the tickets would be `O(n)`."),
        draw.remember(
            "**`x ^ x` is 0.** XOR makes pairs disappear, in any order.",
            "**`x & -x`** keeps only the last 1 of a number.",
            "**Two unknown numbers? Split by a digit in which they differ.**",
        ),
    ]
