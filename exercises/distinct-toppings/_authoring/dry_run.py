def dry_run(portions, most):
    def see(now):
        value = now.portions[now.position]
        if now.line == "continue":
            return list(now.choice), draw.cell(value, "red", True, "same again")
        return list(now.choice), draw.cell(value, "green", note=f"no. {now.position}")

    answer, steps = trace(lambda: distinct_toppings(portions, most), "choice.append(portions[position])", "continue", see=see)
    ordered = sorted(portions)
    skipped = any(box["strike"] for _, box in steps)
    return answer, [
        draw.idea(
            f"Choose up to {most} portions, and don't list the same choice twice. Go through the portions from left to right: after choosing one, only the ones **behind it** can follow. That way, no choice comes twice in another order.",
            "But two portions can be the same topping. Then the second one would give the same choices as the first. So **sort** them, which puts equal ones next to each other, and skip a portion if it is the same as the one just tried in this place.",
        ),
        draw.section(
            "1. Sort the portions",
            draw.row("portions", draw.cells(ordered, "blue", {i: f"no. {i}" for i in range(len(ordered))})),
            code="portions = sorted(portions)",
        ),
        draw.section(
            "2. Try the choices",
            draw_choices("Every box is one choice: read from the start down to it", steps),
            draw.legend(green="A choice", **({"red": "Skipped: it would repeat what is on its left"} if skipped else {})),
            draw.text(f"A choice may have at most {most} portions, so the way down ends there." if len(ordered) > most else "The way down ends when there are no portions left."),
            draw.text("`position > start` is the important part: the first one in each place is always tried. So two equal toppings in one choice are allowed, but the same choice twice is not."),
            code=draw.block("def choose(start):"),
        ),
        draw.section("3. The answer", draw.text("Sorted by length, then by the alphabet."), draw.code(f"return {answer}"), code="return sorted(choices, key=lambda choice: (len(choice), choice))"),
        draw.cost("O(2ⁿ)", "`n` is the number of portions. Each can be in the choice or not, so there are up to 2 × 2 × 2 … choices. Sorting them comes on top.", "O(n)", "The choice that is being built has at most `n` portions. The answers come on top."),
        draw.remember(
            "**All the subsets → backtracking,** with a start position that only goes up.",
            "**Repeats in the input: sort, then skip equal neighbours in the same place.**",
            "**Save a copy** (`choice[:]`), not the list itself.",
        ),
    ]
