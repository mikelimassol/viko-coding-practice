def dry_run(number):
    own = 2476

    def table(value):
        result, notes = trace(lambda: roman(value), "result += roman_num", see=lambda now: (now.number, now.arabic_num, now.roman_num, now.result))
        return result, draw.table(["Left", "Largest that fits", "Write", "So far", "Then left"], [[left, one, sign, done + sign, left - one] for left, one, sign, done in notes])

    answer, first = table(number)
    result, second = table(own)
    return answer, [
        draw.idea(
            "Roman numerals are written from large to small. So always take the **largest value that still fits**, write its sign and subtract it. Go on until nothing is left. This is called **greedy**.",
            "The special cases, such as `IV` for 4 and `CM` for 900, need no extra rule. They stand in the list like all the other values.",
        ),
        draw.section(f"1. This sample: {number}", first, draw.code(f"return {answer!r}"), code=draw.block("while number >= arabic_num:")),
        draw.section(
            f"2. A larger example of our own: {own}",
            second,
            draw.text("`while` and not `if`, because a sign can come up to three times. The list is sorted from large to small, so the code never has to go back."),
            draw.code(f"return {result!r}"),
            code=draw.block("NUMERAL_MAPPINGS = ("),
        ),
        draw.cost("O(1)", "There are 13 values, and Roman numerals only go up to 3999. So the number of steps has a fixed limit of 13 checks and 15 signs.", "O(1)", "The result has at most 15 signs."),
        draw.remember(
            "**Greedy works here because of the values.** With other sets of values, such as coins of 1, 4 and 6, it can fail.",
            "**Put special cases into the data,** not into `if` statements.",
            "**Order matters:** 900 must come before 500.",
        ),
    ]
