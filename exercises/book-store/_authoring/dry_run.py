def dry_run(basket):
    answer = total(basket)
    own = [1, 1, 1, 2, 2, 3, 3, 4, 5]

    def options(books):
        volumes = Counter(books)
        rows = [["no groups", "", f"{len(books)} × 800", f"{len(books) * PER_BOOK:.0f}"]]
        for size in range(len(volumes), 1, -1):
            group = [k for k, _ in volumes.most_common(size)]
            rest = sorted((volumes - Counter(group)).elements())
            rows.append([" ".join(map(str, sorted(group))), " ".join(map(str, rest)) or "nothing", f"{PER_GROUP[size]:.0f} + {_total(rest):.0f}", f"{PER_GROUP[size] + _total(rest):.0f}"])
        return rows

    prices = [[size, f"{100 - round(100 * PER_GROUP[size] / (size * PER_BOOK))}%", f"{PER_GROUP[size]:.0f}"] for size in PER_GROUP]
    this = "There is only one book, so there is nothing to choose." if len(basket) == 1 else "Both books are the same, so they can't be in one group. Each costs the full price."
    return answer, [
        draw.idea(
            "Different books together are cheaper. It seems best to make the largest group each time, but that is a trap: a group of 5 and one of 3 cost more than two groups of 4.",
            "So don't guess. **Try each size** for the first group, work out the best price for the books that are left in the same way, and take the cheapest. A function that calls itself for the smaller rest is called **recursion**.",
        ),
        draw.section(
            "1. The price of a group",
            draw.table(["Different books", "Discount", "Price in cents"], prices),
            code=draw.block("PER_GROUP = {"),
        ),
        draw.section("2. This sample", draw.row("basket", draw.cells(basket, "blue")), draw.text(this), draw.code(f"return {answer:.0f}"), code="price = len(basket) * PER_BOOK"),
        draw.section(
            "3. A larger example of our own",
            draw.row("basket", draw.cells(own, "blue")),
            draw.table(["First group", "Books left", "Group + rest", "Price"], options(own)),
            draw.text("Starting with 4 books is the cheapest here, not with 5. For each group, take the books we have the most of. That leaves the most different books for the next groups."),
            draw.code(f"return {total(own):.0f}"),
            code=draw.block("for size in range(len(volumes), 1, -1):"),
        ),
        draw.cost("O(5ᵍ)", "Roughly: each step tries up to 5 sizes, and `g` is the number of groups. The same rest is worked out many times. Storing the results (**memoization**) would avoid that.", "O(n)", "`n` is the number of books. Each open call holds the books that are left."),
        draw.remember(
            "**The largest discount first is not always the best.** Look for a counterexample before you trust a greedy idea.",
            "**Try every first step, and solve the rest in the same way.**",
            "**Books of one kind are all alike,** so only the counts matter.",
        ),
    ]
