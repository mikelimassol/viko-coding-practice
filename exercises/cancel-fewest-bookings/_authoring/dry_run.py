def dry_run(bookings, cleaning):
    answer, steps = trace(lambda: cancel_fewest_bookings(bookings, cleaning), "if start >= free_from:")
    ordered = [f"{start}–{end}" for start, end in sorted(bookings, key=lambda booking: booking[1])]
    figures, kept, dropped = [], [], []
    for at, now in enumerate(steps):
        fits = now.start >= now.free_from
        (kept if fits else dropped).append(at)
        why = f"starts at {now.start}, and the room is free from {now.free_from}: keep it" if fits else f"starts at {now.start}, but the room is free only from {now.free_from}: cancel it"
        result = f"free again from {now.end} + {cleaning} = {now.end + cleaning}" if fits else f"cancelled = {len(dropped)}"
        figures.append(draw.row(f"{ordered[at]} {why}", draw.cells(ordered, "grey", {at: "now"}, green=kept, red=dropped), result=result))
    return answer, [
        draw.idea(
            "We want to keep as many bookings as possible. Which one should come first? The one that **ends first**, because it leaves the most time for all the others.",
            "Then take the next one that ends first and still fits, and so on. This is a **greedy** solution: it always takes the best next step and never goes back. That isn't always right, but here it is: swapping the first booking for one that ends earlier can never make things worse.",
        ),
        draw.section(
            "1. Go through the bookings by their end",
            *figures,
            draw.legend(green="Kept", red="Cancelled", grey="Not looked at yet"),
            draw.text(f"`free_from` is when the next booking may start: the end of the last kept one, plus {cleaning} minutes of cleaning."),
            code=draw.block("for start, end in sorted(bookings, key=lambda booking: booking[1]):"),
        ),
        draw.section("2. The answer", draw.code(f"return {answer}")),
        draw.cost("O(n log n)", "`n` is the number of bookings. Sorting is the slowest step. After it, each booking is looked at once.", "O(n)", "The sorted list is a copy."),
        draw.remember(
            "**Keep the most bookings → sort by the end.** Sorting by the start or the length gives wrong answers.",
            "**Fewest cancelled = most kept.** It is often easier to think about the other side.",
            "**`>=`:** a booking may start at the very minute the room is free.",
        ),
    ]
