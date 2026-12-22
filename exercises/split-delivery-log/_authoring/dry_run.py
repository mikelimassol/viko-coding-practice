def dry_run(log):
    answer, notes = trace(lambda: split_delivery_log(log), "if position == end:", see=lambda now: (now.position, now.customer, now.start, now.end, len(now.customers), dict(now.last)))
    last = notes[0][5]
    figures, colours, parts = [], {}, 0
    for position, customer, start, end, count, _ in notes:
        done = position == end
        text = f"{customer}: last seen at {last[customer]}, so the part goes on to {end}" + (f". Here it ends: {position - start + 1} deliver{'ies' if position > start else 'y'}, {count} customer{'s' if count > 1 else ''}" if done else "")
        figures.append(draw.row(text, draw.cells(log, "grey", **{"green" if done else "blue": range(start, end + 1), "amber": [] if done else [position]})))
    return answer, [
        draw.idea(
            "All the deliveries to one customer have to be in the same part, and we want as many parts as possible. So close each part **as early as we can**.",
            "When is that? A part can't end before the **last delivery** to any of its customers. So note where each customer comes for the last time. While walking, push the end further out when needed. When we get to the end, the part is complete.",
        ),
        draw.section(
            "1. Where does each customer come last?",
            draw.row("log", draw.cells(log, "plain", {i: str(i) for i in range(len(log))}, blue=sorted(last.values()))),
            draw.legend(blue="The last delivery to this customer"),
            code="last = {customer: position for position, customer in enumerate(log)}",
        ),
        draw.section(
            "2. Walk, and close each part as early as possible",
            *figures,
            draw.legend(amber="Here now", blue="Has to be in this part", green="The part is complete"),
            code=draw.block("for position, customer in enumerate(log):"),
        ),
        draw.section("3. The answer", draw.text("For each part: the number of deliveries, and the number of different customers."), draw.code(f"return {answer}")),
        draw.cost("O(n)", "`n` is the number of deliveries. There are two walks over the log.", "O(c)", "One position for each of the `c` customers, and the set of customers in this part."),
        draw.remember(
            "**Know the last place of everything first,** then one walk is enough.",
            "**A dictionary keeps the last value** when a key comes again. That gives the last place for free.",
            "**As many parts as possible → close each one as early as possible.**",
        ),
    ]
