def dry_run(prices, budget):
    answer, notes = trace(lambda: budget_combinations(prices, budget), "if price == left:", see=lambda now: (list(now.chosen), now.price, now.left))
    ways = [tuple(chosen) for chosen, _, _ in notes]
    steps = []
    for chosen, price, left in notes:
        rest = left - price
        dead = rest and not any(way[: len(chosen)] == tuple(chosen) and len(way) > len(chosen) for way in ways)
        steps.append((chosen[:-1], draw.cell(price, "green" if rest == 0 else "red" if dead else "blue", note=f"left {rest}")))
    order = sorted(set(prices))
    return answer, [
        draw.idea(
            f"Build a combination price by price, and always note how much is **left** of the {budget}. If nothing is left, it is one of the answers. If the next price is too high, go back and try another one. This is called **backtracking**.",
            "`[2, 3, 3]` and `[3, 2, 3]` are the same combination. To get each only once, the prices may never go down: after a 3, only 3 or more may follow.",
        ),
        draw.section(
            "1. Sort the prices, without repeats",
            draw.row("prices", draw.cells(order, "blue")),
            code="prices = sorted(set(prices))",
        ),
        draw.section(
            "2. Try the prices one after another",
            draw_choices("Each way down from the start is one combination", steps),
            draw.legend(green="Nothing left: an answer", blue="Go on", red="Something left, but every price is too high"),
            draw.text("`extend(position, …)` begins at the same position again, so a price can be used more than once. Because the prices are sorted, the first one that is too high ends the loop."),
            code=draw.block("def extend(first, left):"),
        ),
        draw.section("3. The answer", draw.code(f"return {answer}")),
        draw.cost("O(2ⁿ)", "Roughly: the number of ways grows very fast with the budget `n`, because each step can have several choices. No solution can be much faster, because all the combinations have to be written down.", "O(n)", "The longest combination has at most `n` prices, if the lowest price is 1. The answers come on top."),
        draw.remember(
            "**Choose, go on, undo:** `append`, the call, `pop`. The three belong together.",
            "**No doubles: never look back** at earlier prices.",
            "**Copy the list** when you save it (`chosen.copy()`), because it goes on changing.",
        ),
    ]
