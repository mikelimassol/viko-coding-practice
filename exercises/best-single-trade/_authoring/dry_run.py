def dry_run(prices):
    answer, steps = trace(
        lambda: best_single_trade(prices),
        "if price <= cheapest:",
        "return best",
    )
    figures = []
    for now, after in zip(steps, steps[1:]):
        today, buy = now.day - 1, now.cheapest_day - 1
        gain = now.price - now.cheapest
        if today == 0:
            label = f"Day 1: {now.price} is the cheapest price so far, because it is the only one"
        elif gain <= 0:
            word = "the same as" if gain == 0 else "lower than"
            label = f"Day {now.day}: {now.price} is {word} {now.cheapest}, so buying today is better than buying earlier"
        elif gain > now.most:
            label = f"Day {now.day}: selling now gains {gain}, more than the best so far ({now.most}). Remember it"
        else:
            label = f"Day {now.day}: selling now gains {gain}, not more than the best so far ({now.most})"
        figures.append(
            draw.row(
                label,
                draw.cells(
                    prices,
                    "grey",
                    {buy: "cheapest", today: "today"},
                    plain=range(today),
                    blue=[buy],
                    **{"green" if gain > now.most else "amber": [today]},
                ),
                result=f"{now.price} - {now.cheapest} = {gain}" if gain > 0 else "",
            )
        )
        figures.append(draw.code(f"cheapest_day = {after.cheapest_day}, most = {after.most}, best = {after.best}"))
    return answer, [
        draw.idea(
            "You must buy before you sell. So on each day ask one question: **if I sold today, when should I have bought?** The answer is always the cheapest day so far.",
            "That means one walk through the prices is enough. We only carry two things along: the cheapest day so far, and the best trade so far.",
        ),
        draw.section(
            "1. Walk through the days once",
            *figures,
            draw.legend(blue="Cheapest so far", amber="Today", green="Today is a new best sale", grey="Not seen yet"),
            code=draw.block("for day, price in enumerate(prices, start=1):"),
        ),
        draw.section(
            "2. The answer",
            draw.text(
                f"Buy on day {answer[0]} and sell on day {answer[1]}."
                if answer
                else "No day was better than the cheapest day before it, so `best` was never set. `None` means: don't trade."
            ),
            draw.code(f"return {answer}"),
        ),
        draw.cost(
            'O(n)',
            '`n` is the number of days. One loop, and only a comparison or two for each day. Trying every pair of days would be `O(n²)`.',
            'O(1)',
            'Only three things are remembered: the cheapest day, the best gain and the best trade. They take the same space for 5 days or 5 million.',
        ),
        draw.remember(
            "**Keep the cheapest price so far.** You never need the older prices again.",
            "**Compare every day with it:** today's price minus the cheapest one.",
            "**Days count from 1 here**, but list positions count from 0. That is why the code writes `cheapest_day - 1`.",
        ),
    ]
