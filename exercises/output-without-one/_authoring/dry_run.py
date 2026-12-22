FORWARD = draw.block("for factor in factors:")
BACKWARD = draw.block("for machine in reversed(range(len(factors))):")


def dry_run(start, factors):
    numbers = [start, *factors]

    def boxes(machine, after):
        """Blue before the machine, red for the machine itself, `after` behind it."""
        return [
            draw.cell(number, "blue" if at <= machine else after)
            if at != machine + 1
            else draw.cell(number, "red", strike=True)
            for at, number in enumerate(numbers)
        ]

    before, rows, forward = [], [], []
    product = start
    for machine, factor in enumerate(factors):
        before.append(product)
        forward.append(
            draw.row(
                f"Index {machine}: leave out factor {factor}",
                boxes(machine, "grey"),
                joiner="×",
                result=[draw.cell("="), *shown(product, "blue")],
            )
        )
        product *= factor

    answer, after, backward = [0] * len(factors), [0] * len(factors), []
    product = 1
    for machine in reversed(range(len(factors))):
        after[machine] = product
        total = before[machine] * product
        answer[machine] = total % 10_000
        backward.append(
            draw.row(
                f"Index {machine}: put back what comes after it",
                boxes(machine, "green"),
                joiner="×",
                result=[
                    draw.cell(before[machine], "blue"),
                    draw.cell("×"),
                    draw.cell(product, "green"),
                    draw.cell("="),
                    *shown(total, "plain"),
                ],
            )
        )
        product *= factors[machine]

    for machine in range(len(factors)):
        right = " × ".join(map(str, factors[machine + 1 :])) or "1 (nothing missing)"
        left = " × ".join(map(str, numbers[: machine + 1]))
        rows.append([machine, left, f"× {right}", answer[machine]])

    return answer, [
        draw.idea(
            "Taking a machine out means multiplying **everything except** its factor. Doing that from scratch for every machine repeats almost the same work each time.",
            "Instead, split the product at the machine: what comes **before** it, and what comes **after** it. One loop from the front collects the first half for every machine, and one loop from the back collects the second half.",
            "`% 10_000` is the remainder after dividing by 10,000. That is exactly the last four digits, which is all the counter can show.",
        ),
        draw.section(
            "1. What the forward loop calculates",
            draw.text("The forward loop multiplies everything **to the left** of the machine that is taken out."),
            *forward,
            draw.legend(blue="Calculated", red="Taken out", grey="Not calculated yet", **cut(before)),
            draw.code(f"shown = {[number % 10_000 for number in before]}"),
            draw.text("**What's missing?** Everything to the right of each machine."),
            code=FORWARD,
        ),
        draw.section(
            "2. What the backward loop adds",
            draw.text("The backward loop starts at the last machine and multiplies the missing numbers in."),
            *backward,
            draw.legend(blue="From the forward loop", red="Taken out", green="From the backward loop", **cut([b * a for b, a in zip(before, after)])),
            code=BACKWARD,
        ),
        draw.section(
            "3. Put them together",
            draw.table(["Index", "Forward loop", "Backward loop", "Counter shows"], rows),
            draw.code(f"return {answer}"),
        ),
        draw.cost(
            'O(n)',
            "`n` is the number of machines. There are two loops, one after the other, and each passes every machine once. That is 2 × n steps, and the 2 doesn't count.",
            'O(n)',
            'The result has one number per machine. Besides that, there is only the single variable `product`.',
        ),
        draw.remember(
            "**Forward:** everything before me.",
            "**Backward:** everything after me.",
            "**Combined:** everything except me.",
        ),
    ]


def shown(number, tone):
    """The number, and what is left of it on a counter with four digits."""
    if number < 10_000:
        return [draw.cell(number, tone)]
    return [draw.cell(number, tone), draw.cell("→ the counter shows"), draw.cell(number % 10_000, "amber")]


def cut(numbers):
    """The legend for a number that is too long for the counter, if there is one."""
    return {"amber": "Last four digits"} if max(numbers) >= 10_000 else {}
