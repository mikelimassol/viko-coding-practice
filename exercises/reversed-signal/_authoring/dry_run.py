def dry_run(signals, lamps):
    answer = reversed_signal(signals, lamps)
    binary = lambda n, size=lamps: format(n, f"0{size}b") if size else ""
    signal = signals[0]
    result, steps = trace(lambda: turn_round(signal, lamps), "turned = turned << 1 | signal & 1", "return turned")
    figures = []
    for done, now in enumerate(steps[:-1]):
        rest = binary(now.signal, lamps - done)
        new = now.turned << 1 | now.signal & 1
        figures.append(draw.row(f"signal: the last lamp is {'on' if now.signal & 1 else 'off'}. Take it off", draw.cells(rest, "blue", amber=[len(rest) - 1])))
        figures.append(draw.row("turned: put it at the end", draw.cells(binary(new, done + 1), "green", amber=[done]), result=f"{now.turned} × 2 + {now.signal & 1} = {new}"))
    rows = [[n, binary(n), binary(out), out] for n, out in zip(signals, answer)]
    return answer, [
        draw.idea(
            "A signal is a row of lamps, stored as one number. In **binary** (zeros and ones only), each digit is one lamp. We want the row the other way round.",
            "Do it like moving a pile of plates: take the last lamp off one row, and put it at the end of the other. The first one taken ends up furthest to the left.",
        ),
        draw.section(
            f"1. Turn the signal {signal} around, lamp by lamp",
            *figures,
            draw.legend(blue="Still to move", amber="The lamp that moves", green="Moved before"),
            draw.table(["Code", "Meaning"], [["signal & 1", "the last digit: 1 or 0"], ["turned << 1", "move everything one place to the left, and put a 0 at the end"], ["… | bit", "write the digit into that empty place"], ["signal >>= 1", "drop the last digit"]]),
            code=draw.block("for _ in range(lamps):"),
        ),
        draw.section("2. All the signals", draw.table(["Signal", "Its lamps", "Turned", "Number"], rows), draw.code(f"return {answer}")),
        draw.cost("O(s × l)", "`s` is the number of signals and `l` the number of lamps. Each lamp of each signal is moved once.", "O(1)", "There are two numbers for a signal, besides the answer."),
        draw.remember(
            "**Last digit: `n & 1`. Drop it: `n >> 1`. Add one at the end: `n << 1 | bit`.**",
            "**Move all the lamps, also the ones that are off.** Stopping at 0 would lose the zeros in front, and they matter once the row is turned.",
        ),
    ]
