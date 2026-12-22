def dry_run(coins, target):
    def table(kinds, goal):
        result, notes = trace(lambda: find_fewest_coins(kinds, goal), "min_coins_required[change] = final_result", see=lambda now: (now.change, now.final_result, now.last_coin[now.change]))
        return result, notes

    answer = find_fewest_coins(coins, target)
    own, goal = [1, 4, 6], 8
    result, notes = table(own, goal)
    fewest = {0: 0} | {change: count for change, count, _ in notes}
    last = {change: change - before for change, _, before in notes}
    rows = []
    for change in range(1, goal + 1):
        tries = [f"{coin}: {fewest[change - coin]} + 1 = {fewest[change - coin] + 1}" for coin in own if coin <= change]
        rows.append([change, ", ".join(tries), fewest[change], last[change]])
    back, amount = [], goal
    while amount:
        back.append([amount, last[amount], amount - last[amount]])
        amount -= last[amount]
    return answer, [
        draw.idea(
            "Always taking the largest coin can go wrong. With the coins 1, 4 and 6, the amount 8 would be 6 + 1 + 1, but 4 + 4 is better.",
            "So solve **all the smaller amounts first**, from 1 up. To pay an amount, try each coin as the last one. What remains is a smaller amount, and we know its best result already. This is called **dynamic programming**: solve small problems once, write the results down, and use them for the larger ones.",
        ),
        draw.section("1. This sample", draw.text(f"There is a coin of {target}, so one coin is enough. The code still goes through all the amounts from 1 to {target}." if target > 1 else "The amount is 1, and there is a coin of 1."), draw.code(f"return {answer}"), code="min_coins_required[0] = 0"),
        draw.section(
            f"2. A larger example of our own: coins {', '.join(map(str, own))} and the amount {goal}",
            draw.table(["Amount", "Last coin: fewest for the rest + 1", "Fewest", "Last coin"], rows),
            draw.row("min_coins_required", draw.cells([fewest[i] for i in range(goal + 1)], "blue", {i: str(i) for i in range(goal + 1)}, green=[goal])),
            draw.text("Read a line like this: to pay 5 with the coin 4 at the end, 1 remains. That takes 1 coin, so it is 2 coins together."),
            code=draw.block("for change in range(1, target + 1):"),
        ),
        draw.section(
            "3. Which coins were they?",
            draw.table(["Amount", "Last coin", "Remains"], back),
            draw.text("Go back from the amount, always over the last coin, until 0 is left. In the code, `last_coin` holds the amount that remains, so the coin is the difference."),
            draw.code(f"return {result}"),
            code=draw.block("while last_coin[last_coin_value] != -1:"),
        ),
        draw.cost("O(t × c)", "`t` is the amount and `c` the number of different coins. For each amount, every coin is tried once.", "O(t)", "Two lists with one entry for each amount."),
        draw.remember(
            "**Fewest coins → dynamic programming** over the amounts.",
            "**The largest coin first only works for some sets of coins.**",
            "**To find the way and not just the number,** note the last step for each result, and go back.",
        ),
    ]
