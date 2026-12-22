def dry_run(number):
    end = number // 2
    answer = triplets_with_sum(number)
    rows, checks, too_long = [], [], []
    for limit in range(4, end + 1, 4):
        pairs = list(euclidian_coprimes(limit))
        for m, n in pairs:
            a, b, c = sorted((m * m - n * n, 2 * m * n, m * m + n * n))
            rows.append([limit, f"m = {m}, n = {n}", f"{m}² - {n}² = {m * m - n * n}", f"2 × {m} × {n} = {2 * m * n}", f"{m}² + {n}² = {c}"])
            multiples = [[a * k, b * k, c * k] for k in range(1, end // c + 1)]
            if not multiples:
                too_long.append(f"{a}, {b}, {c}")
                continue
            # Close to the answer is enough: the first ones, the hit and its neighbours.
            k = min(range(len(multiples)), key=lambda i: abs(sum(multiples[i]) - number))
            for i in sorted({0, k}):
                total = sum(multiples[i])
                hit = total == number
                checks.append(
                    draw.row(
                        f"{a}, {b}, {c}" + (f" times {i + 1}" if i else ""),
                        draw.cells(multiples[i], "green" if hit else "blue"),
                        "+",
                        f"= {total}" + (f", exactly {number}" if hit else f", not {number}"),
                    )
                )
    return answer, [
        draw.idea(
            "A Pythagorean triplet is three whole numbers with a² + b² = c², such as 3, 4, 5: 9 + 16 = 25. We need the ones whose **sum** is the given number.",
            "Trying all the combinations would be slow. **Euclid's formula** builds triplets directly: take two whole numbers m > n, then `m² - n²`, `2mn` and `m² + n²` always form one. The solution uses it to get the *primitive* triplets, those that are not a multiple of a smaller one.",
            f"All other triplets are multiples: 3, 4, 5 gives 6, 8, 10 and so on. The longest side is shorter than the other two together, so it is less than half the sum. That is why the search ends at {number} // 2 = {end}.",
        ),
        draw.section(
            "1. Build the primitive triplets",
            draw.text("`limit` is 2 × m × n, one of the three sides. `gcd(m, n) == 1` means that m and n share no factor, and `% 2 == 1` that one is even and one is odd. Otherwise the triplet would be a multiple of a smaller one."),
            draw.table(["limit", "m and n", "First side", "Second side", "Longest side"], rows),
            code="calc_1 = member_1 ** 2\ncalc_2 = member_2 ** 2\n\nalpha = calc_1 - calc_2\nbeta = 2 * member_1 * member_2\ngamma = calc_1 + calc_2",
        ),
        draw.section(
            "2. Multiply them, and check the sum",
            draw.text("The code tries every multiple whose longest side still fits. Here you see the first one and the one that comes closest."),
            *checks,
            *([draw.text(f"Not tried, because the longest side is over {end} already: {'; '.join(too_long)}.")] * bool(too_long)),
            draw.legend(green="The right sum", blue="Another sum"),
            code=draw.block("while gamma <= end:") + "\n...\n" + draw.block("return [", "]"),
        ),
        draw.section("3. The answer", draw.code(f"return {answer}")),
        draw.cost(
            'O(n × √n)',
            '`n` is the given sum. For every fourth number up to n / 2, `euclidian_coprimes` tries divisors up to a square root. Going through the multiples adds less than that.',
            'O(1)',
            'The triplets are made one at a time with `yield` and forgotten again. Only the ones with the right sum are kept, and they are the answer.',
        ),
        draw.remember(
            "**Euclid's formula** makes every primitive triplet from two numbers.",
            "**Every other triplet is a multiple** of a primitive one.",
            "**In an interview,** a simpler way is fine: try each a, and work out b and c from the sum.",
        ),
    ]
