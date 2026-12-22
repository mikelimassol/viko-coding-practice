import re


def dry_run(script):
    answer, figures, posts = [], [], []
    everything = [tuple(map(int, re.findall(r"-?\d+", line["run"]))) for line in script[1:]]
    wide, high = max(x for x, _ in everything) + 1, max(y for _, y in everything) + 1

    def picture(label, tones):
        grid = [[draw.cell("y \\ x"), *[draw.cell(x) for x in range(wide + 1)]]]
        for y in range(high, -1, -1):
            grid.append([draw.cell(y), *[draw.cell("●" if (x, y) in posts else "?" if (x, y) in tones else "·", tones.get((x, y), "blue" if (x, y) in posts else "grey")) for x in range(wide + 1)]])
        return draw.grid(label, grid)

    for step, line in zip(play(script, answer), script, strict=True):
        numbers = tuple(map(int, re.findall(r"-?\d+", line["run"])))
        if "add_post" in line["run"]:
            posts.append(numbers)
        elif "remove_post" in line["run"]:
            posts.remove(numbers)
            figures.append(draw.text(f"The post at {numbers} is removed."))
        elif "count_plots" in line["run"]:
            x, y = numbers
            rows, tones = [], {(x, y): "amber"}
            for other in sorted(b for a, b in posts if a == x and b != y):
                side = abs(other - y)
                for column in (x - side, x + side):
                    corners = [(column, y), (column, other)]
                    there = all(corner in posts for corner in corners)
                    rows.append([f"({x}, {other})", side, f"{corners[0]} and {corners[1]}", "a plot" if there else "not both there"])
                    if there:
                        tones |= dict.fromkeys([(x, other), *corners], "green")
            figures.append(picture(f"count_plots({x}, {y}) = {step.value}", tones))
            figures.append(draw.table(["Post above or below", "Side", "The other two corners", ""], rows) if rows else draw.text("There is no post above or below."))
    return answer, [
        draw.idea(
            "How many squares have a corner at the given point? Trying every group of three posts would take far too long.",
            "Go through the posts **straight above and below** the point. Such a post and the point are one side of a square, and that gives its **size**. The other two corners are then fixed: just as far to the left or to the right. Looking whether they are there takes one step with a **set**.",
        ),
        draw.section(
            "1. Store the posts by their x",
            draw.table(["x", "The y of its posts"], [[x, ", ".join(str(b) for a, b in sorted(everything[i] for i, line in enumerate(script[1:]) if "add_post" in line["run"]) if a == x)] for x in sorted({everything[i][0] for i, line in enumerate(script[1:]) if "add_post" in line["run"]})]),
            draw.text("So all the posts above and below a point are found at once."),
            code=draw.block("def add_post(self, x, y):"),
        ),
        draw.section(
            "2. Count the plots",
            *figures,
            draw.legend(amber="The given point", green="The other corners", blue="A post"),
            draw.text("There doesn't have to be a post at the given point itself."),
            code=draw.block("for other_y in self._posts.get(x, ()):"),
        ),
        draw.cost("O(p)", "`p` is the number of posts with the same x. For each one, at most four corners are looked up. Adding and removing take one step.", "O(n)", "All the `n` posts."),
        draw.remember(
            "**Fix one side, and the rest of the square follows.**",
            "**Is it there? → a set.** Grouped by x, it also gives the whole column.",
            "**`get(x, ())`** doesn't create an empty entry, but `self._posts[x]` would.",
        ),
    ]
