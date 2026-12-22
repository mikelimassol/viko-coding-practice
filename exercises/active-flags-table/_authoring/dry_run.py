def dry_run(loads, ranges):
    answer, steps = trace(lambda: active_flags_table(loads, ranges), "return [before[last + 1] - before[first] for first, last in ranges]")
    end = steps[-1]
    width = len(loads)
    tables = [end.table[: 2 ** (number + 1)] for number in range(width)]
    figures = [draw.row("Setting 0: no flag is on, so the load is 0", draw.cells([0], "blue", {0: "0" * width}))]
    for number, (load, now) in enumerate(zip(loads, tables)):
        half = len(now) // 2
        figures.append(
            draw.row(
                f"Flag {number} has load {load}: copy everything so far, and add {load}",
                draw.cells(now, notes={i: format(i, f"0{width}b") for i in range(len(now))}, blue=range(half), green=range(half, len(now))),
            )
        )
    asks = [
        draw.row(
            f"Settings {first} to {last}",
            draw.cells(end.table, "grey", dict(enumerate(map(str, range(len(end.table))))), green=range(first, last + 1)),
            result=f"before[{last + 1}] - before[{first}] = {end.before[last + 1]} - {end.before[first]} = {result}",
        )
        for (first, last), result in zip(ranges, answer)
    ]
    return answer, [
        draw.idea(
            f"With {width} flag{'s' if width > 1 else ''}, there are {' × '.join(['2'] * width)}{f' = {2 ** width}' if width > 1 else ''} settings. The number of a setting, written in **binary** (with zeros and ones only), says which flags are on: 5 is `101`, so flags 0 and 2.",
            "Don't add up the flags of each setting again. Setting `101` is setting `001` with one more flag, and we know that one already. So each new flag **doubles the table**: the old half again, plus the load of the flag.",
        ),
        draw.section(
            "1. Double the table with each flag",
            *figures,
            draw.legend(blue="Known already", green="The same, with one more flag"),
            draw.text("Under each load is the setting in binary. The digit on the right belongs to flag 0."),
            code=draw.block("for load in loads:"),
        ),
        draw.section(
            "2. Add up a range with one subtraction",
            draw.text("`before[n]` is the sum of the first n settings, a **prefix sum**. The sum of a range is what comes up to its end, minus what comes before its start."),
            draw.code(f"before = {end.before}"),
            *asks,
            draw.code(f"return {answer}"),
            code="before = [0, *accumulate(table)]\nreturn [before[last + 1] - before[first] for first, last in ranges]",
        ),
        draw.cost("O(2ⁿ + r)", "`n` is the number of flags and `r` the number of ranges. The table has 2ⁿ entries, each made with one addition. Each range is one subtraction.", "O(2ⁿ)", "Both lists hold one number for each setting."),
        draw.remember(
            "**One more flag doubles the settings:** the old ones, and the old ones with the new flag.",
            "**Build on results you have** instead of starting again. This is called dynamic programming.",
            "**Many sums over ranges? Prefix sums.**",
        ),
    ]
