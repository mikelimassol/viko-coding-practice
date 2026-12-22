def dry_run(prices, ranks):
    figures, done = [], []

    def see(now):
        node = now.node
        waiting = list(now.waiting)
        done.append(node)
        figures.append(
            draw_tree(
                f"Take {node.val}" + (f". Waiting: {', '.join(str(n.val) for n in waiting)}" if waiting else ". Nobody is waiting"),
                prices,
                lambda other: draw.cell(other.val, "green" if other is node else "blue" if any(other is n for n in done) else "amber" if any(other is n for n in waiting) else "grey", note=f"{next(i for i, n in enumerate(done, 1) if n is other)}." if any(other is n for n in done) else ""),
            )
        )

    answer, _ = trace(lambda: kth_cheapest_item(prices, ranks), "cheapest_first.append(node.val)", see=see)
    values = [node.val for node in done]
    rows = [[rank, f"cheapest_first[{rank - 1}]" if rank <= len(values) else f"there are only {len(values)} items", str(found)] for rank, found in zip(ranks, answer)]
    return answer, [
        draw.idea(
            "The prices are in a **binary search tree**: on the left of each price are the lower ones, on the right the ones that are at least as high. So we get them in order if we always take **the left side first, then the price, then the right side**.",
            "The code does this without recursion. Prices whose left side comes first have to wait on a **stack**, a pile where the last one in is the first one out.",
        ),
        draw.section(
            "1. Visit the prices from low to high",
            *figures,
            draw.legend(green="Taken now", blue="Taken before", amber="Waiting on the stack", grey="Not seen yet"),
            draw.text("From each node, go left as far as possible and put everything on the stack. Then take the top one, and go on with its right side."),
            code=draw.block("while waiting or node is not None:"),
        ),
        draw.section(
            "2. Look up the ranks",
            draw.row("cheapest_first", draw.cells(values, "plain", {i: str(i) for i in range(len(values))})),
            draw.table(["Rank", "Where", "Price"], rows),
            draw.text("Rank 1 is at index 0, so take one off."),
            draw.code(f"return {answer}"),
            code="count = len(cheapest_first)\nreturn [cheapest_first[rank - 1] if rank <= count else None for rank in ranks]",
        ),
        draw.cost("O(n + r)", "`n` is the number of items and `r` the number of ranks. Each item goes on the stack once and off once, and each rank is one look-up.", "O(n)", "The list with all the prices."),
        draw.remember(
            "**In-order (left, node, right) gives a search tree sorted.**",
            "**Recursion can be written with a stack.** That also works for very deep trees.",
            "**For one rank only,** you can stop after k prices.",
        ),
    ]
