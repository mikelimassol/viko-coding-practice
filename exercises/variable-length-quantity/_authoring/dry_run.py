def dry_run(function, values):
    if function == "encode":
        answer, steps = trace(lambda: encode(values), "number >>= 7", "return byte_string[::-1]")
        number = values[0]
        bits = format(number, "b")
        size = max(1, -(-len(bits) // 7))
        groups = [format(number, f"0{size * 7}b")[i * 7 : i * 7 + 7] for i in range(size)]
        rows = [[group, "1, more to come" if i < size - 1 else "0, the last one", f"{'1' if i < size - 1 else '0'}{group}", answer[i]] for i, group in enumerate(groups)]
        parts = [
            draw.section(
                "1. Cut the number into groups of 7",
                draw.text(f"{number} in binary is `{bits}`. " + ("It has at most 7 digits, so one group is enough." if size == 1 else f"That is {len(bits)} digits, so it takes {size} groups. The first one is filled up with zeros.")),
                *(draw.row(f"Group {i + 1}", draw.cells(group, "blue" if i < size - 1 else "green")) for i, group in enumerate(groups)),
                draw.text("The code takes the groups from the right: `number & 0x7f` keeps the last 7 digits, and `number >>= 7` drops them. So the list is turned around at the end."),
                code=draw.block("def encode_single(number):"),
            ),
            draw.section("2. Put the marker in front", draw.table(["Group", "Marker", "Byte in binary", "As a number"], rows), draw.code(f"return {answer}")),
        ]
    else:
        answer, steps = trace(lambda: decode(values), "if byte & EIGHT_BIT_MASK == 0:", "return values")
        figures, before = [], 0
        for now in steps[:-1]:
            more = bool(now.byte & 128)
            figures.append(
                draw.row(
                    f"Byte {now.byte}: the marker is {int(more)}, " + ("so more bytes follow" if more else "so the number is complete"),
                    draw.cells(format(now.byte, "08b"), "blue", {0: "marker"}, **{"amber" if more else "green": [0]}),
                    result=f"{before} × 128 + {now.byte & 127} = {now.number}",
                )
            )
            before = now.number if more else 0
        parts = [
            draw.section(
                "1. Read byte by byte",
                *figures,
                draw.legend(amber="More to come", green="The last byte", blue="7 digits of the number"),
                draw.text("`number <<= 7` moves the digits we have 7 places to the left, which is the same as × 128. Then the 7 new ones fit in behind them. If the bytes end while a marker still says *more*, that is an error."),
                draw.code(f"return {answer}"),
                code=draw.block("for idx, byte in enumerate(byte_string):"),
            )
        ]
    return answer, [
        draw.idea(
            "Small numbers should take little space, and large ones as much as they need. A **byte** has 8 binary digits. Use 7 of them for the number, and the first one as a **marker**: 1 means *more bytes follow*, 0 means *this is the last one*.",
            "`0x7f` is `01111111` and `0x80` is `10000000`. With `&`, the first keeps the 7 digits, and the second keeps the marker.",
        ),
        *parts,
        draw.cost("O(n)", "`n` is the number of bytes read or written. Each takes a few steps." + (" (`sum` with lists copies the result again for each number. With many numbers, that gets slow, `O(n²)`.)" if function == "encode" else ""), "O(n)", "The result is a new list."),
        draw.remember(
            "**`&` with a mask** keeps the digits you want.",
            "**A marker in each byte** saves you from storing the length.",
            "**Shift and add** builds a number from its pieces.",
        ),
    ]
