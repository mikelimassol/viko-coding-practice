def dry_run(script):
    answer, figures = [], []
    before = []
    for step in play(script, answer):
        board = step.names["board"]
        now = sorted(board._highest)
        if "KthHighestScore(" in step.line:
            k = board._k
            continue
        score = int(step.line.split("(")[1][:-1])
        if score in before:
            why = "is known already, so nothing changes"
        elif score not in now:
            why = f"is not higher than {before[0]}, the lowest we keep, so it can't matter"
        elif len(before) < k:
            why = f"goes in, because we have fewer than {k} scores"
        else:
            gone = next(s for s in before if s not in now)
            why = f"is higher than {gone}, the lowest we keep, so it takes that place"
        cells = [draw.cell(s, "green" if i == 0 and len(now) == k else "amber" if s == score else "blue", note="top" if i == 0 else "") for i, s in enumerate(now)]
        figures.append(draw.row(f"add({score}): {score} {why}", cells, result=f"the answer is {step.value}" if step.value is not None else f"fewer than {k} scores: None"))
        before = now
    return answer, [
        draw.idea(
            f"We only want the {'highest' if k == 1 else 'k-th highest'} score (here k is {k}). So don't keep all the scores, only the **{k} highest different one{'' if k == 1 else 's'}**. The lowest of these is the answer.",
            "A **heap** gives the smallest of a group at once, and swaps it for a new one quickly. So the answer is always on top, and it is also the first to go when something better comes.",
        ),
        draw.section(
            "1. Add the scores",
            *figures,
            draw.legend(green="Top of the heap: the answer", blue="Higher scores", amber="Just added"),
            draw.text("The set `_known` tells at once whether a score is in the heap. That keeps equal scores from taking two places."),
            code=draw.block("def add(self, score):"),
        ),
        draw.cost("O(log k)", "That is for each new score: putting it into a heap of k items takes about `log k` steps. Reading the top takes one.", "O(k)", "Only k scores are kept, however many arrive."),
        draw.remember(
            "**The k largest → a heap of size k with the *smallest* on top.** It sounds the wrong way round, but the smallest is the one that has to go.",
            "**`heappushpop`** puts one in and takes the smallest out in one step.",
            "**Different scores only?** Keep a set beside the heap.",
        ),
    ]
