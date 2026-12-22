def dry_run(prices, budget):
    answer, steps = trace(lambda: pair_within_budget(prices, budget), "if total > budget:", "return best")
    figures = []
    for now, after in zip(steps, steps[1:]):
        if now.total > budget:
            label, tone = "Too expensive. The cheaper item can't get any cheaper, so give up the dearer one", "red"
        elif after.best != now.best:
            label, tone = "Fits, and is the highest total so far. Try a dearer first item", "green"
        else:
            label, tone = "Fits, but is not higher than the best. Try a dearer first item", "blue"
        figures.append(
            draw.row(
                label,
                draw.cells(prices, "grey", {now.low: "low", now.high: "high"}, plain=range(now.low, now.high), **{tone: [now.low, now.high]}),
                result=f"{prices[now.low]} + {prices[now.high]} = {now.total} {'>' if now.total > budget else '≤'} {budget}",
            )
        )
        figures.append(draw.code(f"best = {after.best}"))
    return answer, [
        draw.idea(
            "The prices are **sorted**, and that is the key. Put one finger (`low`) on the cheapest item and one (`high`) on the dearest.",
            "If the two cost too much, only a smaller `high` can help. If they fit, only a larger `low` can bring us closer to the budget. So every step rules out one item for good, and we never have to try all the pairs.",
        ),
        draw.section(
            "1. Move the two pointers towards each other",
            *figures,
            draw.legend(green="New best pair", blue="Fits", red="Too expensive", grey="Ruled out"),
            code=draw.block("while low < high:"),
        ),
        draw.section("2. The answer", draw.text("The pointers have met, so there are no pairs left."), draw.code(f"return {answer}")),
        draw.cost(
            'O(n)',
            '`n` is the number of prices. Every round rules out one price, so there are at most n - 1 rounds. Trying all the pairs would be `O(n²)`.',
            'O(1)',
            'Only the two pointers and the best pair are kept.',
        ),
        draw.remember(
            "**Sorted list and a pair to find?** Think of two pointers.",
            "**Too much:** move `high` down. **Fits:** move `low` up.",
            "**`total > sum(best)`** and not `>=`: with equal totals, the pair found first has the cheapest item.",
        ),
    ]
