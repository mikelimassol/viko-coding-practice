def dry_run(readings):
    answer, steps = trace(lambda: next_warmer_reading(readings), "waiting.append(hour)", "return waits")
    shown = ["none" if r is None else r for r in readings]
    figures, before = [], []
    at = 0
    for hour, reading in enumerate(readings):
        if reading is None:
            figures.append(draw.row(f"Hour {hour}: no reading, so skip it", draw.cells(shown, "grey", blue=before)))
            continue
        now = steps[at]
        at += 1
        done = [h for h in before if h not in now.waiting]
        label = f"Hour {hour}: {reading} " + (
            "is warmer than hour " + " and hour ".join(f"{h} ({readings[h]})" for h in reversed(done)) + ", so the waiting ends" if done else "is not warmer than anything that waits, so it waits too" if before else "waits, because nothing is known yet"
        )
        before = [*now.waiting, hour]
        figures.append(draw.row(label, draw.cells(shown, "grey", {hour: "now"}, blue=before, green=done, amber=[hour]), result=", ".join(f"waits[{h}] = {hour} - {h} = {hour - h}" for h in reversed(done))))
        figures.append(draw.code(f"waiting = {before}"))
    return answer, [
        draw.idea(
            "For each hour, we want to know how long it takes until it is warmer. Looking ahead from every hour is slow, because many hours look at the same readings.",
            "Turn it around: keep a list of the hours that are **still waiting**. A new reading ends the waiting of all the colder ones. They are at the end of the list, because a warmer reading has always cleared out the colder ones before it.",
            "Such a list is called a **monotonic stack**: the readings in it never go up, and we only touch its end.",
        ),
        draw.section(
            "1. Let each reading end the waiting of colder ones",
            *figures,
            draw.legend(amber="This hour", blue="Still waiting", green="Waiting ends now", grey="Done, or not reached yet"),
            code=draw.block("for hour, reading in enumerate(readings):"),
        ),
        draw.section(
            "2. The answer",
            draw.text(f"Nothing warmer came for the hours that are still waiting ({', '.join(map(str, before))}), so they keep `None`."),
            draw.code(f"return {answer}"),
        ),
        draw.cost("O(n)", "`n` is the number of readings. Each hour joins the list once and leaves it at most once, so the inner `while` takes at most n steps in total.", "O(n)", "If it only gets colder, every hour is still waiting at the end."),
        draw.remember(
            "**\"The next larger one\" → monotonic stack.**",
            "**Store the hour, not the temperature:** you can look up the temperature, and you need the hour for the answer.",
            "**Equal is not warmer:** `<` and not `<=`.",
        ),
    ]
