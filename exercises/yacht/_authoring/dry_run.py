def dry_run(script):
    answer = []
    for step in play(script, answer):
        pass
    dice = eval(script[0]["run"].split("(")[1].split("]")[0] + "]")
    different = sorted(set(dice))
    others = [("ONES", ONES), ("THREES", THREES), ("FULL_HOUSE", FULL_HOUSE), ("FOUR_OF_A_KIND", FOUR_OF_A_KIND), ("LITTLE_STRAIGHT", LITTLE_STRAIGHT), ("CHOICE", CHOICE)]
    return answer, [
        draw.idea(
            "Each category has its own rule, so each gets its **own small function**. All of them stand in a list, and the category is simply the position in that list. So `functions[category]` picks the right rule without a chain of `if`.",
        ),
        draw.section(
            "1. Pick the rule",
            draw.text("`YACHT` is 0, so `functions[0]` is `yacht`. `partial(sum_of_numbers, 1)` makes a new function out of `sum_of_numbers` with its first argument already filled in. That way, six categories share one rule."),
            code=draw.block("def score(dice, category):"),
        ),
        draw.section(
            "2. Are all five dice the same?",
            draw.row("The dice", draw.cells(dice, "green" if len(different) == 1 else "blue")),
            draw.row("As a set, each number is there once", draw.cells(different, "green" if len(different) == 1 else "red"), result=f"{len(different)} different number{'' if len(different) == 1 else 's'}: {answer[0]} points"),
            draw.code(f"{script[0]['run']} = {answer[0]}"),
            code=draw.block("def yacht(dice):"),
        ),
        draw.section(
            "3. The same dice in other categories",
            draw.table(["Category", "Points"], [[name, score(dice, number)] for name, number in others]),
            draw.text("`Counter(dice)` counts how often each number comes up. A full house has the counts 3 and 2. For a straight, the set of the dice has to be exactly 1 to 5, or 2 to 6."),
        ),
        draw.cost("O(1)", "There are always five dice, so every rule takes a few steps.", "O(1)", "A set or a counter of five dice stays small."),
        draw.remember(
            "**Functions in a list or a dictionary** replace a long `if` and `elif`.",
            "**All the same: `len(set(items)) == 1`.**",
            "**`partial`** fills in some arguments of a function in advance.",
        ),
    ]
