def dry_run(coins, amount):
    def ways_with(kinds):
        return trace(lambda: change_combinations(coins[:kinds], amount), "return ways[amount]", see=lambda now: list(now.ways))[1][0]

    lines = [ways_with(kinds) for kinds in range(len(coins) + 1)]
    figures = []
    for kind, (value, count) in enumerate(coins, start=1):
        before, after = lines[kind - 1], lines[kind]
        used = range(most(value, count, amount))
        figures.append(
            draw.grid(
                f"Coins of {value}, {count} of them",
                [
                    [draw.cell("total"), *draw.cells(range(amount + 1), "plain")],
                    [draw.cell("before"), *draw.cells(before, "grey", blue=[amount - number * value for number in used])],
                    [draw.cell("now"), *draw.cells(after, "grey", green=[amount])],
                ],
            )
        )
        terms = [f"{number} coin{'s' if number != 1 else ''}, {amount - number * value} left: {before[amount - number * value]}" for number in used]
        figures.append(draw.text(f"For the total {amount}: " + "; ".join(terms) + f". Together {after[amount]}."))
    answer = change_combinations(coins, amount)
    return answer, [
        draw.idea(
            "In how many ways can the amount be paid, if there is only a limited number of each coin? The order of the coins doesn't matter.",
            "Take one kind of coin after another. For each total, ask: **how many coins of this kind do we use?** None, one, two, and so on. What is left must be paid with the kinds before, and we have counted those ways already. This is **dynamic programming**.",
            "Because each kind has its turn only once, 1 + 2 and 2 + 1 are never counted as two different ways.",
        ),
        draw.section(
            "1. One kind of coin after another",
            draw.row("With no coins at all", draw.cells(lines[0], "blue", {i: f"total {i}" for i in range(amount + 1)})),
            draw.text("Without coins, only 0 can be paid, in 1 way: by paying nothing."),
            *figures,
            draw.legend(green="The total we need", blue="What it is added up from"),
            code=draw.block("for value, count in coins:"),
        ),
        draw.section("2. The answer", draw.code(f"return {answer}"), code="return ways[amount]"),
        draw.cost("O(k × a × c)", "`k` is the number of kinds, `a` the amount and `c` the number of coins of a kind. For each kind and each total, every number of coins is tried.", "O(a)", "One count for each total. Only the last line is kept."),
        draw.remember(
            "**Combinations and not orders → coins in the outer loop,** totals in the inner one.",
            "**A limited number of coins: read from the old line.** Otherwise, a coin could be used again and again.",
            "**1 way to pay nothing.** It is the start for all the others.",
        ),
    ]
