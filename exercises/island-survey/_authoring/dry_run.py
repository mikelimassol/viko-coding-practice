COLLECT = draw.block("land = {")
WALK = """\
while land:
    # A list instead of recursion: a winding island would exceed Python's limit.
    to_visit = [land.pop()]
    area = 0
    while to_visit:
        row, column = to_visit.pop()
        area += 1
            ...
            if neighbour in land:
                land.remove(neighbour)
                to_visit.append(neighbour)
    count += 1
    largest = max(largest, area)"""


def dry_run(grid):
    land = [(r, c) for r, line in enumerate(grid) for c, square in enumerate(line) if square == "#"]
    left = set(land)
    done, islands, walk = set(), [], []

    def picture(label, now, waiting):
        def box(r, c):
            if grid[r][c] == ".":
                return draw.cell("·", "grey")
            tone = (
                "red" if (r, c) == now
                else "amber" if (r, c) in waiting
                else "green" if (r, c) in done
                else "blue"
            )
            return draw.cell("#", tone)

        return draw.grid(label, [[box(r, c) for c in range(len(line))] for r, line in enumerate(grid)])

    # Drawn now, while nothing has been counted.
    photo = picture("The photo", None, ())
    for start in land:
        if start not in left:
            continue
        left.remove(start)
        to_visit, area = [start], 0
        walk.append(draw.text(f"**Island {len(islands) + 1}.** `land` is not empty, so {start} starts a new island."))
        while to_visit:
            now = row, column = to_visit.pop()
            area += 1
            found = []
            for square in ((row - 1, column), (row + 1, column), (row, column - 1), (row, column + 1)):
                if square in left:
                    left.remove(square)
                    to_visit.append(square)
                    found.append(square)
            news = f"finds {' and '.join(map(str, found))}" if found else "no new land beside it"
            walk.append(picture(f"Visit {now}: area = {area}, {news}", now, to_visit))
            done.add(now)
        islands.append(area)
        walk.append(
            draw.code(f"count = {len(islands)}, largest = max({max(islands[:-1], default=0)}, {area}) = {max(islands)}")
        )
    answer = [len(islands), max(islands, default=0)]
    return answer, [
        draw.idea(
            "Think of walking on the map. Step onto any piece of land, then keep stepping to land beside it until there is nowhere new to go. That was one whole island.",
            "`land` is a **set**: a collection that can tell at once whether it holds something. A square is taken out of it as soon as it is found, so nobody counts it twice.",
            "`to_visit` is a to-do list: squares we have found but not stood on yet. `pop()` takes the last one off the list.",
        ),
        draw.section(
            "1. Collect the land",
            draw.text(f"Every `#` goes into the set `land`: {len(land)} squares. Water is never looked at again."),
            photo,
            code=COLLECT,
        ),
        draw.section(
            "2. Walk over one island after another",
            draw.text("`land.pop()` may take any square, because a set has no order. Here we go from the top left; the answer is the same."),
            draw.legend(red="Visiting", amber="In to_visit", green="Counted", blue="Still in land"),
            *walk,
            code=WALK,
        ),
        draw.section(
            "3. The answer",
            draw.table(["Island", "Squares"], [[number, area] for number, area in enumerate(islands, start=1)]),
            draw.code(f"return {answer}"),
        ),
        draw.cost(
            'O(rows × columns)',
            'Every square goes into `land` at most once and is taken out once. For each land square we look at 4 neighbours, and 4 is a constant. So the work grows with the number of squares.',
            'O(rows × columns)',
            'If everything is land, the set holds every square of the grid.',
        ),
        draw.remember(
            "**A new start** is a new island.",
            "**A walk** covers the whole island, side by side, never across a corner.",
            "**Take a square out of `land` when you find it**, so it is counted once.",
        ),
    ]
