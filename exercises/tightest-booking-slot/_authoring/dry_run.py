def dry_run(slots, times):
    answer, steps = trace(lambda: tightest_booking_slot(slots, times), "while started and started[0][2] <= time:", "if started:")
    figures, last = [], None
    waiting = {}
    for now in steps:
        if now.line.startswith("while"):
            waiting.setdefault(now.guest, now.started)
            continue
        before = waiting[now.guest]
        gone = [slot for slot in before if slot not in now.started]
        cells = [draw.cell(f"slot {p}", "red" if (l, p, e) in gone else "blue", strike=(l, p, e) in gone, note=f"{l} min, until {e}") for l, p, e in sorted(before)]
        if now.started:
            best = now.started[0]
            index = sorted(before).index(best)
            cells[index]["tone"] = "green"
        out = f" Slot {' and '.join(str(p) for _, p, _ in gone)} is over, so it goes for good." if gone else ""
        figures.append(draw.row(f"Guest {now.guest} comes at {now.time}.{out}", cells, result=f"shortest: slot {now.started[0][1]}" if now.started else "no slot is open: None"))
    return answer, [
        draw.idea(
            "Each guest wants the **shortest** slot that is open at their time. Searching all the slots for every guest is slow.",
            "Take the guests **in the order of their times**, not in the order given. Then slots only ever start and end as time goes on. Open slots wait in a **heap**, a list that always gives you its smallest item quickly. Here that is the shortest slot.",
            "Slots that are over don't have to be searched for. We throw one away only when it comes to the top.",
        ),
        draw.section(
            "1. Sort slots and guests by time",
            draw.table(["Slot", "Open", "Length"], [[i, f"{a} to {b}", b - a] for i, (a, b) in enumerate(slots)]),
            draw.row("Guests in the order they come", [draw.cell(times[g], "grey", note=f"guest {g}") for g in sorted(range(len(times)), key=lambda g: times[g])]),
            code="by_start = sorted(range(len(slots)), key=lambda position: slots[position][0])",
        ),
        draw.section(
            "2. Serve one guest after another",
            *figures,
            draw.legend(green="The shortest open slot", blue="Also open, or not looked at", red="Over"),
            draw.text("A slot that ends at the very minute of the guest is over, because of `<=`."),
            code=draw.block("while following < len(slots) and slots[by_start[following]][0] <= time:", "assigned[guest] = started[0][1]"),
        ),
        draw.section("3. The answer", draw.text("`assigned[guest]` puts each result at the guest's own place, so the answer is in the order given."), draw.code(f"return {answer}")),
        draw.cost("O(n log n)", "`n` is the number of slots and guests together. Sorting takes that long, and each slot goes into the heap once and out at most once, for `log n` steps each.", "O(n)", "The heap can hold all the slots."),
        draw.remember(
            "**You may answer questions in any order.** Sort them, and put the answers back in their places.",
            "**The smallest of a changing group → heap.**",
            "**Lazy removal:** leave old items in the heap until they come to the top.",
        ),
    ]
