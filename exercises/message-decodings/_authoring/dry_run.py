def dry_run(message):
    answer, notes = trace(lambda: message_decodings(message), "before, ways = ways, ways + pairs", see=lambda now: (now.digit, now.previous, now.before, now.ways, now.pairs))
    rows, part = [], ""
    for digit, previous, before, ways, pairs in notes:
        part += digit
        if not previous:
            two = "there is no digit before"
        elif pairs:
            two = f"{previous + digit}: yes, {before}"
        else:
            two = f"{previous + digit}: not from 10 to 25"
        rows.append([part, f"{digit}: {ways}", two, ways + pairs])

    def readings(rest):
        if not rest:
            yield []
        for size in (1, 2):
            if len(rest) >= size and (size == 1 or "10" <= rest[:2] <= "25"):
                for following in readings(rest[size:]):
                    yield [rest[:size], *following]

    ways = list(readings(message))
    return answer, [
        draw.idea(
            "Each letter is written as a number from 0 to 25. So a digit can be a letter by itself, or it can be the second half of a letter from 10 to 25.",
            "Go through the message and count the ways to read it **up to each digit**. If the digit is a letter by itself, there are as many ways as up to the digit before. If it makes a pair with the digit before, add the ways up to the digit **before the pair**. This is **dynamic programming**: each count is built from the last two.",
        ),
        draw.section(
            "1. Digit by digit",
            draw.table(["Message up to here", "As one digit", "As a pair", "Ways"], rows),
            draw.text("At the start, there is 1 way to read nothing. That makes the first digit come out right."),
            code=draw.block("for digit in message:"),
        ),
        draw.section(
            "2. The answer",
            *[draw.row(f"Way {number}", draw.cells(way, "green")) for number, way in enumerate(ways, start=1)],
            draw.text("The code only counts the ways. They are written out here to check the number."),
            draw.code(f"return {answer}"),
            code="before, ways = 0, 1",
        ),
        draw.cost("O(n)", "`n` is the number of digits. Each is looked at once. Writing out all the ways would take far longer, because there can be very many.", "O(1)", "Only the last two counts and the last digit are kept."),
        draw.remember(
            "**How many ways? → add up the ways of the smaller parts.**",
            "**A pair must be from 10 to 25:** `05` is not a letter, but two of them.",
            "**Start with 1 way for nothing,** not with 0.",
        ),
    ]
