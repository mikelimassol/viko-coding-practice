def step(now, search_list, value):
    there = search_list[now.middle]
    if there > value:
        why = f"{there} is too large, so {value} can only be to the left. Drop the right half"
    elif there < value:
        why = f"{there} is too small, so {value} can only be to the right. Drop the left half"
    else:
        why = f"{there} is what we are looking for"
    notes = {}
    for name, at in (("low", now.low), ("middle", now.middle), ("high", now.high)):
        notes[at] = f"{notes[at]}, {name}" if at in notes else name
    return draw.row(
            why,
            draw.cells(search_list, "grey", notes, blue=range(now.low, now.high + 1), **{"green" if there == value else "amber": [now.middle]}),
            result=f"middle = ({now.low} + {now.high}) // 2 = {now.middle}",
        )


def dry_run(search_list, value):
    def picture(search_list, value):
        answer, steps = trace(lambda: find(search_list, value), "if search_list[middle] > value:")
        return answer, [step(now, search_list, value) for now in steps]

    answer, figures = picture(search_list, value)
    own = [1, 3, 4, 6, 8, 9, 11]
    _, own_figures = picture(own, 8)

    return answer, [
        draw.idea(
            "The list is **sorted**, so one look in the middle tells us which half to forget. It is how you look up a word in a paper dictionary: open it in the middle, and go on in the right half.",
            "`low` and `high` mark the part where the value can still be. Each step halves it.",
        ),
        draw.section(
            "1. Halve the list again and again",
            *figures,
            draw.text(f"Found at the first look. A search of our own takes longer: 8 in `{own}`."),
            *own_figures,
            draw.legend(blue="Can still hold the value", amber="Looked at", green="Found", grey="Ruled out"),
            code=draw.block("while low <= high:"),
        ),
        draw.section(
            "2. The answer",
            draw.text("If the value is not in the list, `low` passes `high`, nothing is left, and the function raises a `ValueError`."),
            draw.code(f"return {answer}"),
        ),
        draw.cost("O(log n)", "`n` is the length of the list. Each step halves what is left, so a million numbers need about 20 steps.", "O(1)", "Only three positions are kept."),
        draw.remember(
            "**Sorted? Think of binary search.**",
            "**`middle - 1` and `middle + 1`:** the middle itself is ruled out too. Without that, the loop might never end.",
            "**`<=`, not `<`:** when `low == high`, there is still one number to check.",
        ),
    ]
