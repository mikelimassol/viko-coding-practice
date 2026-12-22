def dry_run(orders, cooldown):
    answer, steps = trace(lambda: cooldown_scheduler(orders, cooldown), "if cooling and cooling[0][0] == minute:", "if not ready:")
    begins = [now for now in steps if now.line.startswith("if cooling")]
    middles = [now for now in steps if now.line.startswith("if not")]
    figures = []
    for begin, now, made in zip(begins, middles, answer):
        back = [dish for _, _, dish in begin.cooling if dish not in [d for _, _, d in now.cooling]]
        ready = sorted(now.ready)
        text = f"**Minute {now.minute}.**" + (f" The pan for {back[0]} is cold again." if back else "")
        figures.append(draw.text(text))
        figures.append(draw.row("Ready", [draw.cell(dish, "green" if i == 0 else "blue", note=f"{-left} left") for i, (left, dish) in enumerate(ready)], result=f"make {made}" if made else "nothing is ready: wait"))
        if now.cooling:
            figures.append(draw.row("Cooling down", [draw.cell(dish, "amber", note=f"ready at {at}, {-left} left") for at, left, dish in now.cooling]))
    counts = Counter(orders)
    return answer, [
        draw.idea(
            f"After a dish is made, its pan has to cool down for {cooldown} minute{'' if cooldown == 1 else 's'} before the same dish can be made again. Which dish should come next? The one with the **most orders left**, because it needs the most breaks.",
            "Two collections do the work. `ready` is a **heap**, which always gives the dish with the most orders. `cooling` is a **queue**, first in, first out: the pan that was used first is cold first.",
            "Python's heap gives the *smallest* item. So the counts are stored with a minus: -3 is smaller than -1.",
        ),
        draw.section(
            "1. Count the orders",
            draw.table(["Dish", "Orders"], list(counts.items())),
            code=draw.block("ready = [(-count, dish) for dish, count in Counter(orders).items()]", "heapify(ready)"),
        ),
        draw.section(
            "2. Plan minute by minute",
            *figures,
            draw.legend(green="Made now", blue="Also ready", amber="Pan is hot"),
            draw.text("If two dishes have the same number of orders left, the name decides, because it comes second in the pair."),
            code=draw.block("while ready or cooling:"),
        ),
        draw.section("3. The answer", draw.code(f"return {answer}")),
        draw.cost("O(m log d)", "`m` is the number of minutes in the plan and `d` the number of different dishes. In each minute, at most one dish goes into the heap and one comes out, for `log d` steps each.", "O(d)", "Each dish is in the heap or in the queue, never in both. The plan itself comes on top."),
        draw.remember(
            "**Always the most urgent one → heap.** Things that wait for a fixed time → queue.",
            "**Largest first with Python's heap: store the negative.**",
            "**Do the one with the most left first,** or it is left over at the end, with long breaks.",
        ),
    ]
