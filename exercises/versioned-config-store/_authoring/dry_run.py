def dry_run(script):
    answer, figures, asks = [], [], []
    for step in play(script, answer):
        store = step.names["store"]
        call = step.line.removeprefix("store.").removeprefix("store = ")
        if call.startswith(("set", "delete")):
            key = call.split('"')[1]
            values = ["None" if v is None else v for v in store._values[key]]
            last = len(values) - 1
            figures.append(draw.row(f"{call}: " + ("a deletion is stored as None" if call.startswith("delete") else "add it at the end"), draw.cells(values, "blue", {i: f"from {t}" for i, t in enumerate(store._times[key])}, green=[last])))
        elif call.startswith("get"):
            key = call.split('"')[1]
            time = int(call.split(", ")[1][:-1])
            times = store._times[key]
            count = sum(t <= time for t in times)
            values = ["None" if v is None else v for v in store._values[key]]
            asks.append(draw.row(f"{call}: {count} of the changes had happened by time {time}", draw.cells(values, "grey", {i: f"from {t}" for i, t in enumerate(times)}, blue=range(count), green=[count - 1]), result=f"the last of them: {step.value}"))
    return answer, [
        draw.idea(
            "We are asked what a setting **was** at some time in the past. So nothing may be overwritten: every change is added at the end of a list for its key, with its time.",
            "Changes arrive in the order of time, so each list is sorted. Then **binary search** finds the last change that isn't after the time we ask for.",
        ),
        draw.section(
            "1. Write every change at the end",
            *figures,
            draw.legend(green="New", blue="Older versions"),
            draw.text("There are two lists for each key, one for the times and one for the values. The same position in both belongs together."),
            code=draw.block("def set(self, key, value, time):"),
        ),
        draw.section(
            "2. Find the version of that time",
            *asks,
            draw.legend(green="The answer", blue="Had happened by then", grey="Later"),
            draw.text("`bisect_right` returns how many times are at most the given one. If it is 0, the key didn't exist yet, and the answer is `None`."),
            code=draw.block("def get(self, key, time):"),
        ),
        draw.cost("O(log n)", "`n` is the number of changes of the key. That is for `get`, which halves the list again and again. `set` and `delete` only add at the end, `O(1)`.", "O(n)", "Every change is kept for ever."),
        draw.remember(
            "**Questions about the past? Keep every version with its time.**",
            "**The last one at or before t: `bisect_right(times, t) - 1`.**",
            "**A deletion is a version too,** or the old value would come back.",
        ),
    ]
