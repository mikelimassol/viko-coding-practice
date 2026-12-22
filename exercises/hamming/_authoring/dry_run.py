def dry_run(strand_a, strand_b):
    answer = distance(strand_a, strand_b)

    def picture(one, two):
        different = [i for i, (a, b) in enumerate(zip(one, two)) if a != b]
        same = [i for i in range(len(one)) if i not in different]
        return [
            draw.row("strand_a", draw.cells(one, green=same, red=different)),
            draw.row("strand_b", draw.cells(two, green=same, red=different), result=f"{len(different)} different"),
        ]

    own = ("GATTACA", "GACTATA")
    return answer, [
        draw.idea(
            "The Hamming distance is the number of places where two strands of the same length differ. Put them above each other and count the pairs that don't match.",
            "`zip` does the \"above each other\": it gives the first of both, then the second of both, and so on.",
        ),
        draw.section(
            "1. Check the lengths",
            draw.text(f"{len(strand_a)} and {len(strand_b)} are equal, so we can compare. For strands of different lengths there is no answer, and the function raises an error."),
            code=draw.block("if len(strand_a) != len(strand_b):"),
        ),
        draw.section(
            "2. Count the pairs that differ",
            draw.text("`a_part != b_part` is `True` or `False`. When you add them up, `True` counts as 1 and `False` as 0, so `sum` counts the differences."),
            *(picture(strand_a, strand_b) if strand_a else [draw.text("Both strands are empty here. There are no pairs, and the sum of nothing is 0.")]),
            draw.code(f"return {answer}"),
            draw.text("This sample has no differences, so here is a longer example of our own:"),
            *picture(*own),
            draw.legend(green="Same", red="Different"),
            draw.code(f"distance{own} = {distance(*own)}"),
            code="return sum(a_part != b_part for a_part, b_part in zip(strand_a, strand_b))",
        ),
        draw.cost("O(n)", "`n` is the length of a strand. Every pair is compared once.", "O(1)", "Only the count is kept. The pairs are made one at a time."),
        draw.remember(
            "**`zip` walks through two lists side by side.**",
            "**`sum` of comparisons counts** how often something is true.",
            "**`zip` stops at the shorter one** without a word, so check the lengths first.",
        ),
    ]
