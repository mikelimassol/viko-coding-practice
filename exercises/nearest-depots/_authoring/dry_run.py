def dry_run(depots, van, k):
    answer = nearest_depots(depots, van, k)
    size = [(x - van[0]) ** 2 + (y - van[1]) ** 2 for x, y in depots]
    rows = [[n, f"({x}, {y})", f"({x} - {van[0]})² + ({y} - {van[1]})²", size[n]] for n, (x, y) in enumerate(depots)]
    order = sorted(range(len(depots)), key=lambda n: size[n])
    return answer, [
        draw.idea(
            f"Work out how far each depot is, and take the {k} smallest distances.",
            "The real distance needs a square root. But we only want to **compare**, and the squares have the same order: if 9 is less than 25, then 3 is less than 5. So leave out the root. The numbers stay whole and exact.",
        ),
        draw.section(
            "1. Work out the squared distances",
            draw.text("The distance is the long side of a triangle with a right angle: one side is the difference in x, the other the difference in y."),
            draw.table(["Depot", "Place", "Squared distance", "Value"], rows),
            code=draw.block("def distance(number):"),
        ),
        draw.section(
            f"2. Take the {k} nearest",
            draw.row("Sorted by distance", draw.cells([f"depot {n}" for n in order], "grey", {i: str(size[n]) for i, n in enumerate(order)}, green=range(k))),
            draw.legend(green="Taken", grey="Too far"),
            draw.text(f"`nsmallest` doesn't really sort everything. It keeps only the best {k} in a **heap** while it looks at each depot once. With equal distances, the lower number comes first."),
            draw.code(f"return {answer}"),
            code="return heapq.nsmallest(k, range(len(depots)), key=distance)",
        ),
        draw.cost("O(n log k)", "`n` is the number of depots. Each is compared with the best k, and putting one into a heap of k items takes about `log k` steps. Sorting everything would be `O(n log n)`.", "O(k)", "Only the best k are kept."),
        draw.remember(
            "**The k smallest → `heapq.nsmallest`.**",
            "**Compare squared distances.** No root, no rounding.",
            "**Sort the numbers of the depots by a key,** and you still know which is which.",
        ),
    ]
