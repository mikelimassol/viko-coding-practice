def dry_run(log, times):
    answer = rotated_log_search(log, times)
    oldest, steps = trace(lambda: find_oldest(log), "if log[middle] > log[high]:", "return low")
    figures = []
    for now in steps[:-1]:
        right = log[now.middle] > log[now.high]
        notes = {}
        for name, at in (("low", now.low), ("middle", now.middle), ("high", now.high)):
            notes[at] = f"{notes[at]}, {name}" if at in notes else name
        figures.append(
            draw.row(
                f"{log[now.middle]} is {'later' if right else 'earlier'} than {log[now.high]}, so the oldest entry is " + ("to the right of the middle" if right else "at the middle or to its left"),
                draw.cells(log, "grey", notes, blue=range(now.low, now.high + 1), amber=[now.middle]),
            )
        )
    figures.append(draw.row(f"low and high have met: the oldest entry is at position {oldest}", draw.cells(log, "grey", {oldest: "oldest"}, green=[oldest])))
    asks = []
    for time, position in zip(times, answer):
        early = time <= log[-1]
        part = range(oldest, len(log)) if early else range(oldest)
        where = f"{time} {'is not later' if early else 'is later'} than the last entry ({log[-1]}), so look in the {'right' if early else 'left'} part"
        asks.append(draw.row(where, draw.cells(log, "grey", blue=part, green=[] if position is None else [position]), result="no entry is that late: None" if position is None else f"the first entry from {time} on is at {position}"))
    return answer, [
        draw.idea(
            "The log is a ring: when it is full, new entries overwrite the oldest ones. So it is made of **two sorted parts**, and there is one place where the time jumps back.",
            "First find that jump. Then each question is a normal **binary search** in one of the parts: look in the middle, and forget the half that can't hold the answer.",
        ),
        draw.section(
            "1. Find the oldest entry",
            *figures,
            draw.legend(blue="Can still hold the jump", amber="The middle", green="The oldest entry", grey="Ruled out"),
            draw.text("We compare with the **last** entry, not the first. If the middle is later than the last entry, the jump must lie between them."),
            code=draw.block("def find_oldest(log):"),
        ),
        draw.section(
            "2. Answer each question in the right part",
            *asks,
            draw.legend(blue="The part that is searched", green="The answer", grey="The other part"),
            draw.text("`bisect_left(log, time, oldest)` is Python's binary search. The last arguments limit it to one part. It returns the first position whose time is not earlier."),
            draw.code(f"return {answer}"),
            code=draw.block("for time in times:"),
        ),
        draw.cost("O(q log n)", "`n` is the number of entries and `q` the number of questions. Every search halves its part until one place is left.", "O(1)", "Nothing is copied. `log[oldest:]` would make a copy, so the borders are passed instead."),
        draw.remember(
            "**Sorted, but turned? Two sorted parts.** Find the jump first.",
            "**Compare the middle with the last entry** to know on which side the jump is.",
            "**`bisect_left`** saves you from writing the search yourself. Know its `lo` and `hi`.",
        ),
    ]
