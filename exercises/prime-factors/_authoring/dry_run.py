def dry_run(value):
    def table(number):
        result, notes = trace(lambda: factors(number), "factor_list.append(divisor)", see=lambda now: (int(now.value), now.divisor))
        return result, draw.table(["Number", "Smallest divisor", "What remains"], [[left, divisor, left // divisor] for left, divisor in notes])

    answer = factors(value)
    own = 90
    result, longer = table(own)
    this = [draw.text("1 has no prime factors. The loop doesn't even start.")] if value == 1 else [table(value)[1]]
    return answer, [
        draw.idea(
            "Every number is a product of primes, for example 12 = 2 × 2 × 3. To find them, divide by 2 as often as it works, then by 3, by 4, and so on, until 1 is left.",
            "Don't we have to check whether each divisor is a prime? No. When we get to 4, all the 2s have been **taken out already**, so 4 can't fit any more. Only primes can ever divide what is left.",
        ),
        draw.section("1. This sample", *this, draw.code(f"return {answer}"), code="while value > 1:"),
        draw.section(
            f"2. A larger example of our own: {own}",
            longer,
            draw.row("The factors", draw.cells(result, "green"), joiner="×", result=f"= {own}"),
            draw.text("4 is tried between 3 and 5, but it doesn't fit."),
            draw.code(f"return {result}"),
            code=draw.block("while value % divisor == 0:", "divisor += 1"),
        ),
        draw.cost("O(n)", "In the worst case, `n` is a prime. Then every number up to `n` is tried. Stopping at the square root and taking what is left as the last prime would make it O(√n).", "O(log n)", "The list of factors. Each is at least 2, so there are at most log n of them."),
        draw.remember(
            "**Divide by the smallest divisor as often as possible,** then go on.",
            "**`while` and not `if`,** because a prime can come up several times.",
            "**Use `//=` here and not `/=`.** `/` makes a decimal number, and those are not exact when they get very large.",
        ),
    ]
