def dry_run(weights, trips, slots):
    answer = minimum_truck_capacity(weights, trips, slots)
    check = draw.section(
        "1. Are there enough places?",
        draw.text(f"{trips} trip{'s' if trips > 1 else ''} with {slots} places each have room for {trips * slots} parcels, and there are {len(weights)}. " + ("That fits, so a large enough truck will do." if answer else "No truck is large enough for that, so the answer is `None`.")),
        code=draw.block("if len(weights) > trips * slots:"),
    )

    def load(capacity):
        groups, total, count = [[]], 0, 0
        for weight in weights:
            if total + weight > capacity or count == slots:
                groups.append([])
                total = count = 0
            groups[-1].append(weight)
            total += weight
            count += 1
        return groups

    parts = [check]
    if answer is not None:
        _, steps = trace(lambda: minimum_truck_capacity(weights, trips, slots), "if trips_needed(weights, middle, slots) <= trips:")
        figures = []
        for now in [*steps, None]:
            capacity = now.middle if now else answer
            groups = load(capacity)
            fits = len(groups) <= trips
            tones = ["blue", "amber", "green", "grey"]
            cells = [draw.cell(w, tones[i % 4]) for i, group in enumerate(groups) for w in group]
            if now:
                figures.append(draw.row(f"Between {now.low} and {now.high}, try {capacity}: " + ("enough, so try less" if fits else "too small, so try more"), cells, result=f"{len(groups)} trip{'s' if len(groups) > 1 else ''}, {trips} allowed"))
            else:
                figures.append(draw.row(f"low and high have met at {capacity}", cells, result=" | ".join(str(sum(g)) for g in groups) + " per trip"))
        parts.append(
            draw.section(
                "2. Search for the smallest capacity",
                draw.text(f"It is at least {max(weights)}, the heaviest parcel, and at most {sum(weights)}, everything in one trip. Each colour is one trip."),
                *figures,
                code=draw.block("while low < high:"),
            )
        )
        parts.append(
            draw.section(
                "3. Count the trips for one capacity",
                draw.text("The parcels have to stay in order. So fill each trip as far as it goes, and start a new one when the next parcel is too heavy or all the places are taken."),
                draw.code(f"return {answer}"),
                code=draw.block("def trips_needed(weights, capacity, slots):"),
            )
        )
    return answer, [
        draw.idea(
            "It is hard to work out the best capacity directly. But it is easy to **check** one: load the truck, and count the trips.",
            "And there is an order in it: if a capacity is enough, every larger one is too. So we can use **binary search on the answer**: try a capacity in the middle, and forget the half that can't hold the smallest one.",
        ),
        *parts,
        draw.cost("O(n log s)", "`n` is the number of parcels and `s` their total weight. The range up to s is halved again and again, and each check goes through all the parcels.", "O(1)", "Only a few numbers are kept."),
        draw.remember(
            "**\"The smallest X that is enough\" → binary search on the answer.**",
            "**You need a check that goes from no to yes only once,** as X grows.",
            "**`high = middle`, not `middle - 1`:** the middle was enough, so it may be the answer itself.",
        ),
    ]
