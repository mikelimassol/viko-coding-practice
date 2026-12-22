def dry_run(trips, target):
    answer, steps = trace(lambda: count_stretches(trips, target), "starts[start] += 1", "return stretches")
    figures, before = [], 0
    floors = [0]
    for now in steps[:-1]:
        floors.append(now.floor)
        at = len(floors) - 1
        wanted = now.floor - target
        earlier = [i for i in range(at - 1) if floors[i] == wanted]
        found = now.stretches - before
        before = now.stretches
        label = f"Trip {at} ({now.trip:+}): from floor {now.start} to {now.floor}. A stretch ending here must have started on floor {wanted}"
        figures.append(
            draw.row(
                label,
                draw.cells(floors, "grey", {i: "start" if i == 0 else f"after {i}" for i in range(len(floors))}, green=earlier, blue=[at]),
                result=f"we were there {found} time{'' if found == 1 else 's'} before the last trip, stretches = {now.stretches}",
            )
        )
    return answer, [
        draw.idea(
            f"A stretch is two or more trips in a row, and we want those that move the lift by exactly {target} floors in total. Adding up every possible stretch would take long.",
            "Instead, write down the **floor after each trip**. The movement of a stretch is simply: floor at its end minus floor at its start. This is called a **prefix sum**.",
            f"So for each floor we reach, we ask: how often were we on the floor `floor - {target}` before? Each time is one stretch. The dictionary `starts` keeps that count.",
        ),
        draw.section(
            "1. Follow the lift",
            *figures,
            draw.legend(blue="Where we are now", green="Starts of a stretch that fits", grey="Other floors"),
            draw.text("The current trip's own start is added to `starts` only **after** the check. Otherwise, a single trip would count as a stretch."),
            code=draw.block("for trip in trips:"),
        ),
        draw.section("2. The answer", draw.code(f"return {answer}")),
        draw.cost("O(n)", "`n` is the number of trips. One loop, with one lookup and one update of the dictionary for each trip.", "O(n)", "`starts` can hold a different floor for every trip."),
        draw.remember(
            "**Sum of a stretch = running total at the end - running total at the start.**",
            "**Count the totals you have seen** in a dictionary, and one pass is enough.",
            "**This also works with negative numbers.** A sliding window would not.",
        ),
    ]
