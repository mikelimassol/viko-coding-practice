def dry_run(first, second):
    answer, steps = trace(lambda: taste_match(first, second), "if film == other_film:", "return total")
    figures = []
    for now, after in zip(steps, steps[1:]):
        same = now.film == now.other_film
        if same:
            label = f"Both rated film {now.film}: multiply the stars, then move on in both lists"
        else:
            low = min(now.film, now.other_film)
            label = f"Film {low} is the smaller number, so it can't come up in the other list any more. Move on there"
        tone = "green" if same else "amber"
        for name, ratings, at in (("first", first, now.i), ("second", second, now.j)):
            figures.append(
                draw.row(
                    label if name == "first" else "second",
                    draw.cells(
                        [f"film {film}: {stars}" for film, stars in ratings],
                        "plain",
                        {at: "i" if name == "first" else "j"},
                        grey=range(at),
                        **{tone: [at]},
                    ),
                    result=f"{now.stars} × {now.other_stars} = {now.stars * now.other_stars}, total = {after.total}" if same and name == "second" else "",
                )
            )
    end = steps[-1]
    return answer, [
        draw.idea(
            "We add up *stars × stars* for the films that **both** people rated. Both lists are sorted by film number, so we can read them side by side, like comparing two sorted lists of names with one finger on each.",
            "If the fingers are on different films, the smaller number can be skipped: the other list is already past it. If they are on the same film, we have a match.",
        ),
        draw.section(
            "1. Read both lists side by side",
            *figures,
            draw.legend(green="The same film", amber="Compared", grey="Done", plain="Still to come"),
            draw.text(f"The {'first' if end.i == len(first) else 'second'} list has ended, so there can be no more matches."),
            code=draw.block("while i < len(first) and j < len(second):"),
        ),
        draw.section(
            "2. The answer",
            draw.text("They have no film in common. `total` was never set, and `None` says so. That is not the same as a total of 0." if answer is None else f"The total is {answer}."),
            draw.code(f"return {answer}"),
        ),
        draw.cost(
            'O(n + m)',
            '`n` and `m` are the lengths of the two lists. Every round moves at least one finger forward, and no finger ever goes back.',
            'O(1)',
            'Only two positions and the total are kept.',
        ),
        draw.remember(
            "**Two sorted lists:** one pointer in each, and move the one with the smaller value.",
            "**`None` and 0 mean different things:** nothing in common, or a sum that happens to be 0.",
            "**`(total or 0)`** turns the `None` from the start into 0 for the first match.",
        ),
    ]
