def dry_run(first, second, moments):
    answer = merged_median(first, second, moments)
    figures = []
    for (a, b), result in zip(moments, answer):
        value, steps = trace(lambda: median(first, a, second, b), "if first[middle] < second[before - middle - 1]:", "following = []")
        end = steps[-1]
        before = end.before
        figures.append(draw.text(f"**The first {a} of `first` and the first {b} of `second`.** That is {a + b} readings, so {before} of them come{'s' if before == 1 else ''} before the median."))
        for now in steps[:-1]:
            one, two = first[now.middle], second[before - now.middle - 1]
            more = one < two
            figures.append(
                draw.text(
                    f"Could {now.middle} from `first` be enough? Compare {one} with {two}: "
                    + (f"{one} is smaller, so it has to come before the median too. Take more from `first`." if more else f"{one} is not smaller, so we don't need more than {now.middle} from `first`.")
                )
            )
        from_first, from_second = end.low, before - end.low
        nexts = [first[from_first]] if from_first < a else []
        others = [second[from_second]] if from_second < b else []
        figures.append(draw.row("first", draw.cells(first, blue=range(from_first), grey=range(a, len(first)), amber=[from_first] if nexts else [])))
        figures.append(
            draw.row("second", draw.cells(second, blue=range(from_second), grey=range(b, len(second)), amber=[from_second] if others else []), result=f"the lower of {' and '.join(map(str, nexts + others))} is {result}" if len(nexts + others) > 1 else f"only {result} is next")
        )
    return answer, [
        draw.idea(
            "The median is the value in the middle when everything is sorted. We could merge both lists each time, but that is slow for many questions.",
            "We only need to know **how many readings before the median come from each list**. If `low` come from `first`, the rest must come from `second`. Both lists are sorted, so **binary search** finds that number: try the middle, and halve the range.",
        ),
        draw.section(
            "1. Split both lists for each question",
            *figures,
            draw.legend(blue="Before the median", amber="Next one: the median is the lower", grey="Not there yet at this moment"),
            draw.text("With an even number of readings, `(a + b) // 2` makes this the upper one of the two in the middle, as the task asks."),
            code=draw.block("while low < high:"),
        ),
        draw.section(
            "2. The next reading is the median",
            draw.text("The `if`s are there because one of the lists may have no reading left."),
            draw.code(f"return {answer}"),
            code=draw.block("following = []", "return min(following)"),
        ),
        draw.cost("O(m log n)", "`m` is the number of questions and `n` the number of readings. Each question halves its range until one place is left. Merging the lists would take `O(m × n)`.", "O(1)", "A few numbers, besides the answer."),
        draw.remember(
            "**Don't merge if you only need one position.** Find out how many come from each list.",
            "**Fix one number, and the other follows:** `before - low`.",
            "**Two sorted lists are twice a reason** to think of binary search.",
        ),
    ]
