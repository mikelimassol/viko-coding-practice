def dry_run(feeds):
    names, lists = [], []
    for feed in feeds:
        values = []
        while feed:
            values.append(feed.val)
            feed = feed.next
        lists.append(values)
    answer, steps = trace(
        lambda: merge_sorted_feeds(feeds),
        "if last is front or value != last.val:",
        see=lambda now: SimpleNamespace(value=now.value, number=now.number, upcoming=sorted((v, n) for v, n, _ in now.upcoming), last=None if now.last is now.front else now.last.val),
    )
    figures, out = [], []
    for now in steps:
        repeat = now.value == now.last
        if not repeat:
            out.append(now.value)
        figures.append(draw.row("The next post of each feed" + (f". {now.value} is in the result already, so skip it" if repeat else f". The smallest is {now.value}"), [draw.cell(v, "red" if i == 0 and repeat else "green" if i == 0 else "blue", note=f"feed {n}") for i, (v, n) in enumerate(now.upcoming)]))
        figures.append(draw.row("Result", draw.cells(out, "plain", **({} if repeat else {"green": [len(out) - 1]})), joiner="→"))
    merged = []
    node = answer
    while node:
        merged.append(node.val)
        node = node.next
    return answer, [
        draw.idea(
            "Each feed is sorted. So the smallest post of all must be the **first one of some feed**. Take it, and the next post of that feed moves up.",
            "To find the smallest of the first posts quickly, keep them in a **heap**: a list that always has its smallest item on top. It holds only one post for each feed.",
        ),
        draw.section(
            "1. Put the first post of each feed into the heap",
            *(draw.row(f"feed {i}", draw.cells(values, "grey", **({"blue": [0]} if values else {})), joiner="→") if values else draw.text(f"Feed {i} is empty, so it is left out.") for i, values in enumerate(lists)),
            draw.text("Each entry is (value, number of the feed, node). If two values are equal, the number decides. Without it, Python would try to compare the nodes and fail."),
            code="upcoming = [(post.val, number, post) for number, post in enumerate(feeds) if post]\nheapify(upcoming)",
        ),
        draw.section(
            "2. Always take the smallest",
            *figures,
            draw.legend(green="Taken now", blue="Waiting in the heap", red="A repeat"),
            draw.text("`heapreplace` takes the top off and puts the next post of the same feed in, in one step."),
            code=draw.block("while upcoming:"),
        ),
        draw.section("3. The answer", draw.code("return " + " → ".join(map(str, merged)))),
        draw.cost("O(n log k)", "`n` is the number of posts and `k` the number of feeds. Each post goes through the heap once, and with k items in it, that takes about `log k` steps.", "O(k)", "The heap has one entry for each feed. The new list with the result comes on top."),
        draw.remember(
            "**Merge many sorted lists → a heap with the first item of each.**",
            "**Add a number to break ties** when the last part can't be compared.",
            "**The result is sorted,** so a repeat is always next to its twin. Comparing with the last one is enough.",
        ),
    ]
