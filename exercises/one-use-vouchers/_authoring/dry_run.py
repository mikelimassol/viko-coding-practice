def dry_run(vouchers, amount):
    def see(now):
        before = list(now.chosen)
        if now.line == "break":
            return before, draw.cell(now.value, "red", True)
        if now.line == "continue":
            return before, draw.cell(now.value, "grey", True)
        rest = now.remaining - now.value
        return before, draw.cell(now.value, "green" if rest == 0 else "blue", note=f"left {rest}")

    answer, steps = trace(lambda: one_use_vouchers(vouchers, amount), "chosen.append(value)", "break", "continue", see=see)
    return answer, [
        draw.idea(
            f"Which vouchers add up to exactly {amount}? Choose one, note how much is **left**, and go on with the ones behind it. If nothing is left, we have an answer. If the next voucher is too big, go back. This is called **backtracking**.",
            "Each voucher can be used only once, so the next choice starts **one place further on**. Two vouchers can have the same value. To avoid the same answer twice, skip a value that was just tried in the same place.",
        ),
        draw.section("1. Sort the vouchers", draw.row("vouchers", draw.cells(sorted(vouchers), "blue")), code="vouchers = sorted(vouchers)"),
        draw.section(
            "2. Try the vouchers one after another",
            draw_choices("Each way down to a green box is one answer", steps, root="·"),
            draw.legend(green="Nothing left: an answer", blue="Go on", red="Too big, and so are all behind it", **({"grey": "The same value again: skip it"} if any(box["tone"] == "grey" for _, box in steps) else {})),
            draw.text("A blue box with nothing that fits below it is a dead end."),
            code=draw.block("for position in range(start, len(vouchers)):"),
        ),
        draw.section("3. The answer", draw.code(f"return {answer}"), code="return sorted(combinations, key=lambda values: (len(values), values))"),
        draw.cost("O(2ⁿ)", "`n` is the number of vouchers. Each is used or not, so there can be 2 × 2 × 2 … ways. Going back when a voucher is too big saves many of them.", "O(n)", "The combination we are building. The answers come on top."),
        draw.remember(
            "**Use once: go on with `position + 1`.** Use many times: go on with `position`.",
            "**`break` and `continue`:** too big ends the loop, a repeat only skips one.",
            "**Sorting pays twice:** for the early end, and for finding repeats.",
        ),
    ]
