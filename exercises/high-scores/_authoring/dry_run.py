def dry_run(script):
    answer = []
    for step in play(script, answer):
        scores = step.names["scores"]
    line = script[-1]["run"]
    ordered = sorted(scores, reverse=True)
    if "latest" in line:
        code, why = "return self.scores[-1]", "Position -1 is the last item of a list. That is the newest score, because scores are added at the end."
        figures = [draw.row("scores", draw.cells(scores, "grey", {len(scores) - 1: "[-1]"}, green=[len(scores) - 1]))]
    elif "personal_best" in line:
        code, why = "return max(self.scores)", "`max` goes through the list once and remembers the largest number so far."
        figures, best = [], None
        for i, score in enumerate(scores):
            new = best is None or score > best
            best = score if new else best
            figures.append(draw.row(f"{score}: " + ("the largest so far" if new else f"not more than {best}"), draw.cells(scores, "grey", blue=range(i), **{"green" if new else "amber": [i]})))
    else:
        code, why = "return sorted(self.scores, reverse=True)[:3]", "`sorted` makes a new list, and `reverse=True` puts the largest first. `[:3]` takes the first three. If there are fewer, it takes what there is, without an error."
        figures = [draw.row("scores", draw.cells(scores, "blue")), draw.row("Sorted, largest first", draw.cells(ordered, "grey", green=range(3)))]
    return answer, [
        draw.idea("The class keeps the list of scores and answers questions about it. Python has a ready tool for each question. The skill is to know which one, and what it costs."),
        draw.section("1. Answer the question", draw.text(why), *figures, code=code),
        draw.section("2. The answer", draw.code(f"{line} = {answer[-1]}")),
        draw.cost(
            "O(1)" if "latest" in line else "O(n)" if "best" in line else "O(n log n)",
            "The last item of a list is found in one step." if "latest" in line else "`n` is the number of scores. `max` looks at each one once." if "best" in line else "`n` is the number of scores. The whole list is sorted, although we need only three. `heapq.nlargest(3, scores)` would take `O(n)`.",
            "O(n)" if "three" in line else "O(1)",
            "`sorted` makes a copy of the list." if "three" in line else "Nothing is copied.",
        ),
        draw.remember(
            "**`[-1]`** is the last item, **`[:3]`** the first three.",
            "**`sorted` returns a new list,** `list.sort` changes the list itself. Here the original order has to stay, or `latest` would be wrong afterwards.",
        ),
    ]
