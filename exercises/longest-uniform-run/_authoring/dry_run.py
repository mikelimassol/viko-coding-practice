def dry_run(bulbs, spares):
    answer, steps = trace(
        lambda: longest_uniform_run(bulbs, spares),
        "while end - start - max(counts.values()) > spares:",
        "if end - start > best[1]:",
        "return best",
    )
    figures = []
    for number, now in enumerate(steps[:-1]):
        size = now.end - now.start
        counts = {colour: count for colour, count in now.counts.items() if count}
        common = max(counts.values())
        swaps = size - common
        state = f"length {size} - {common} of the most common colour = {swaps} to swap"
        if now.line.startswith("while"):
            if swaps <= spares:
                continue
            label = f"Too many: only {spares} spare{'' if spares == 1 else 's'}. Drop the first bulb of the window"
            tone = "red"
        else:
            new = size > now.best[1]
            label = f"Window from {now.start} to {now.end - 1} works" + (", and is the longest so far" if new else f", but {now.best[1]} is still the longest")
            tone = "green" if new else "blue"
        figures.append(
            draw.row(label, draw.cells(bulbs, "grey", {now.start: "start"}, **{tone: range(now.start, now.end)}), result=state)
        )
    return answer, [
        draw.idea(
            "We want the longest stretch that can be made one colour. In any stretch, the cheapest way is to **keep the most common colour** and swap all the other bulbs.",
            "So a stretch works if: its length minus the count of its most common colour is at most the number of spares.",
            "A **sliding window** finds the longest one: let it grow at the right end, and when it needs too many swaps, shrink it at the left end. `counts` is a `Counter`, a dictionary that counts how often each colour is inside.",
        ),
        draw.section(
            "1. Slide the window",
            *figures,
            draw.legend(green="Longest so far", blue="Works", red="Needs too many swaps", grey="Outside the window"),
            code=draw.block("for end, colour in enumerate(bulbs, start=1):"),
        ),
        draw.section(
            "2. The answer",
            draw.text(f"The longest stretch starts at position {answer[0]} and has {answer[1]} bulb{'' if answer[1] == 1 else 's'}."),
            draw.code(f"return {answer}"),
        ),
        draw.cost(
            'O(n × colours)',
            '`n` is the number of bulbs. Each bulb enters the window once and leaves it at most once. At each step, `max` looks through the counts of all the colours. There are only a few, so in practice it is close to `O(n)`.',
            'O(colours)',
            '`counts` has one number per colour, however long the row of bulbs is.',
        ),
        draw.remember(
            "**Grow at the right, shrink at the left.** Neither end ever moves back, so the walk is fast.",
            "**Swaps needed = length - most common colour.**",
            "**Use `>` and not `>=`** when you compare with the best, so the first of two equally long stretches wins.",
        ),
    ]
