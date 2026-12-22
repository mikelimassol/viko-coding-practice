def dry_run(prices, rest):
    answer, notes = trace(lambda: trading_with_rest_days(prices, rest), "without.append(max(without[-1], sold))", see=lambda now: (now.day, now.sold, now.before, now.holding, list(now.without)))
    rows = [[0, prices[0], "–", f"0 - {prices[0]} = {-prices[0]}", -prices[0], 0]]
    holding = -prices[0]
    for day, sold, before, after, without in notes:
        rows.append([day, prices[day], f"{holding} + {prices[day]} = {sold}", f"{before} - {prices[day]} = {before - prices[day]}", after, max(without[-1], sold)])
        holding = after
    return answer, [
        draw.idea(
            "On each day we can buy, sell or wait, and after a sale we have to rest. Trying all the plans would take far too long. But for the future, only one thing matters: do we **have a clock or not**?",
            "So keep two numbers for each day: the highest profit **with** a clock in the shop, and **without** one. With a clock: we had it already, or we buy it today. Without: we had none already, or we sell it today. This is **dynamic programming** with two states.",
            f"Only buying has to look back. The last sale must be at least {rest + 1} day{'s' if rest else ''} ago." if rest else "There are no rest days here, so we can buy again on the day after a sale.",
        ),
        draw.section(
            "1. Day by day",
            draw.table(["Day", "Price", "Sell today", "Buy today", "With a clock", "Without"], rows),
            draw.text("*With a clock* is the higher one of yesterday's value and *Buy today*. *Without* is the higher one of yesterday's value and *Sell today*. A negative number is money that we have paid out."),
            code=draw.block("for day in range(1, len(prices)):"),
        ),
        draw.section("2. The answer", draw.text("At the end, we want to have no clock left. One that isn't sold was only a cost." + ("" if answer else " The price only falls, so it is best to do nothing.")), draw.code(f"return {answer}"), code="return without[-1]"),
        draw.cost("O(n)", "`n` is the number of days. Each needs only a few calculations.", "O(n)", "The profits without a clock are kept for all the days, because buying looks back over the rest days."),
        draw.remember(
            "**Buying and selling → one number for each state,** with and without.",
            "**A rest is a look further back:** `day - rest - 1` and not `day - 1`.",
            "**Doing nothing is allowed,** so the profit is never below 0.",
        ),
    ]
