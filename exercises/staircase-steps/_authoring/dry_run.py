def dry_run(stairs, sizes, broken):
    answer, notes = trace(lambda: staircase_steps(stairs, sizes, broken), "return ways[stairs]", see=lambda now: list(now.ways))
    ways = notes[0]
    figures = []
    for stair in range(1, stairs + 1):
        if stair in broken:
            figures.append(draw.row(f"Stair {stair} is broken: 0 ways", draw.cells(["0" if i == stair else ways[i] if i < stair else "" for i in range(stairs + 1)], "grey", {i: str(i) for i in range(stairs + 1)}, red=[stair])))
            continue
        come = [stair - size for size in sizes if size <= stair]
        text = " + ".join(str(ways[i]) for i in come)
        figures.append(
            draw.row(
                f"Stair {stair}: from stair {' or '.join(map(str, come))}" + (f", {text} = {ways[stair]}" if len(come) > 1 else f", {ways[stair]}") + (" way" if ways[stair] == 1 else " ways"),
                draw.cells([ways[i] if i <= stair else "" for i in range(stairs + 1)], "grey", {i: str(i) for i in range(stairs + 1)}, blue=come, green=[stair]),
            )
        )
    return answer, [
        draw.idea(
            f"In how many ways can we get to the top? Think about the **last step**. Each step has a size of {' or '.join(map(str, sizes))}, so to stand on a stair, we must have come from one of the stairs below it, just one step away.",
            "So the number of ways to a stair is the **sum of the ways** to the stairs we can come from. Start at the bottom and work up. This is **dynamic programming**: each result is made from smaller ones that are known already.",
        ),
        draw.section(
            "1. From the bottom to the top",
            *figures,
            draw.legend(green="This stair", blue="Where we can come from", **({"red": "Broken"} if broken else {})),
            draw.text("The number below each box is the stair. The ground, 0, counts as 1 way: just stand there."),
            code=draw.block("for stair in range(1, stairs + 1):"),
        ),
        draw.section("2. The answer", draw.code(f"return {answer}"), code="return ways[stairs]"),
        draw.cost("O(n × s)", "`n` is the number of stairs and `s` the number of step sizes. For each stair, every size is looked at once.", "O(n)", "One count for each stair."),
        draw.remember(
            "**How many ways? → think about the last step,** and add up.",
            "**The start is 1, not 0.** Otherwise everything stays 0.",
            "**A blocked place has 0 ways,** and the rest works without a change.",
        ),
    ]
