def dry_run(start, factor, added, days, modulus):
    answer, notes = trace(lambda: fast_growth_factor(start, factor, added, days, modulus), "if days % 2 == 1:", see=lambda now: (now.days, now.number, now.factor, now.added))
    rows, size = [], 1
    for left, number, times, plus in notes:
        odd = left % 2 == 1
        new = (number * times + plus) % modulus
        rows.append([left, f"{size} day{'s' if size > 1 else ''}: × {times} + {plus}", f"({number} × {times} + {plus}) % {modulus} = {new}" if odd else "even, so skip it"])
        size *= 2
    slow, number = [], start % modulus
    for day in range(1, days + 1):
        slow.append([day, f"({number} × {factor} + {added}) % {modulus}", (number * factor + added) % modulus])
        number = (number * factor + added) % modulus
    first, second = notes[0], notes[1]
    return answer, [
        draw.idea(
            f"Each day, the number is multiplied by {factor} and {added} is added. Doing that day by day is easy, but with a billion days it takes far too long.",
            "The trick is to make **larger blocks**. Two days together are again *times something, plus something*. From two such blocks we get one for 4 days, then for 8, 16 and so on. Any number of days can be put together from these blocks, such as 13 = 8 + 4 + 1. This is called **fast exponentiation**.",
        ),
        draw.section(
            "1. Day by day, to compare",
            draw.table(["Day", "Calculation", "Number"], slow),
            code="number = start % modulus",
        ),
        draw.section(
            "2. With blocks",
            draw.table(["Days left", "Block", "Use the block?"], rows),
            draw.text(f"How two days become one block: ({first[2]} × x + {first[3]}) × {first[2]} + {first[3]} is the same as {first[2] ** 2} × x + {first[3] * first[2] + first[3]}. With the rest of {modulus}, that is × {second[2]} + {second[3]}."),
            draw.text("If the number of days left is odd, the current block is used. Then the days are halved, and the block gets twice as long."),
            code=draw.block("while days > 0:"),
        ),
        draw.section("3. The answer", draw.text("Both ways give the same number."), draw.code(f"return {answer}"), code="return number"),
        draw.cost("O(log d)", "`d` is the number of days. It is halved in each round, so a billion days take only about 30 rounds.", "O(1)", "Only a few numbers. Because of the rest, they stay small."),
        draw.remember(
            "**The same step very often → double the step** instead of repeating it.",
            "**Take the rest after every calculation.** The result is the same, and the numbers stay small.",
            "**Work out the new `added` before the new `factor`,** because it needs the old one.",
        ),
    ]
