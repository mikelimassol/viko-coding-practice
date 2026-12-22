def dry_run(target, size, exclude):
    answer = combinations(target, size, exclude)
    total, count, out = 9, 2, [4]
    own, notes = trace(lambda: combinations(total, count, out), "if sum(seq) == target and len(seq) == size:", see=lambda now: (now.seq, list(now.possible)))
    possible = notes[0][1]
    pairs = [seq for seq, _ in notes if len(seq) == count]
    rows = [[f"{a} + {b}", a + b, "yes" if a + b == total else "no"] for a, b in pairs if a <= 3]
    return answer, [
        draw.idea(
            "Which different digits add up to the target? The digits from 1 to 9 are few, so we can simply **try all the groups** and keep the ones with the right sum and the right size.",
            "`itertools.combinations` gives every group once, in rising order. So `[1, 8]` comes, but `[8, 1]` doesn't.",
        ),
        draw.section(
            "1. This sample",
            draw.text(f"The cage has only one cell, so its digit must be the target itself, {target}."),
            draw.code(f"return {answer}"),
            code="if size == 1:\n    return [[target]]",
        ),
        draw.section(
            f"2. A larger example of our own: {count} cells with the sum {total}, without the digit {out[0]}",
            draw.row("possible", draw.cells(possible, "blue")),
            draw.table(["Group", "Sum", f"{total}?"], rows),
            draw.text("These are the pairs that begin with 1, 2 or 3. The others are tried too, but none of them fits: their other digit is ruled out, or the pair has been found already."),
            draw.code(f"return {own}"),
            code=draw.block("for index in range(len(possible), 0, -1):"),
        ),
        draw.cost("O(2ⁿ)", "`n` is the number of digits that are allowed. The code tries the groups of every size, and there are 2 × 2 × 2 … of them. With at most 9 digits, that is still quick. Trying only groups of the right size would be better.", "O(n)", "One group at a time. The answers come on top."),
        draw.remember(
            "**All groups of a fixed size → `itertools.combinations(items, size)`.**",
            "**Small numbers allow simple solutions.** 9 digits have only 512 groups.",
            "**Be careful with the limit** in `possible`: it is a rough guess here. Digits from 1 to 9 would be the clear way to write it.",
        ),
    ]
