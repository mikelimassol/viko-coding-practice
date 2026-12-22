def dry_run(scans):
    answer, steps = trace(lambda: odd_badge_out(scans), "left_over ^= badge", "return left_over or None")
    width = max(scans).bit_length()
    figures = []
    for at, now in enumerate(steps[:-1]):
        after = now.left_over ^ now.badge
        seen = scans[:at].count(now.badge)
        figures.append(
            draw.row(
                f"Badge {now.badge}: " + ("it comes again, so it cancels out" if seen % 2 else "mix it in"),
                draw.cells(scans, "grey", blue=range(at), amber=[at]),
                result=f"{now.left_over:0{width}b} ^ {now.badge:0{width}b} = {after:0{width}b}, which is {after}",
            )
        )
    return answer, [
        draw.idea(
            "Every badge is scanned an even number of times, except at most one. Counting them all needs a table. There is a way with a single number: **XOR** (`^`).",
            "XOR compares two numbers digit by digit in **binary** (zeros and ones only), and gives a 1 where they differ. So a number XOR itself is 0. XOR all the scans together, and every pair cancels out, wherever its two scans are. What is left is the odd one.",
        ),
        draw.section(
            "1. Mix all the scans together",
            *figures,
            draw.legend(amber="This scan", blue="Mixed in already", grey="Still to come"),
            code=draw.block("for badge in scans:"),
        ),
        draw.section(
            "2. The answer",
            draw.text(f"{steps[-1].left_over} is left over. " + ("That is the badge without a partner." if answer else "Badge numbers start at 1, so 0 means that everything cancelled out.")),
            draw.code(f"return {answer}"),
            code="return left_over or None",
        ),
        draw.cost("O(n)", "`n` is the number of scans. Each is mixed in once.", "O(1)", "Only one number is kept, however many scans there are."),
        draw.remember(
            "**\"All in pairs but one\" → XOR everything.**",
            "**`x ^ x` is 0, and `x ^ 0` is x.** The order doesn't matter.",
            "**`x or None`** turns a 0 into `None`.",
        ),
    ]
