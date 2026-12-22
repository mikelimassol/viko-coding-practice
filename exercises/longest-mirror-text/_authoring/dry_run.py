def dry_run(text):
    answer, notes = trace(lambda: longest_mirror_text(text), "if right - left - 1 > len(longest):", see=lambda now: (now.middle, now.left, now.right, now.longest))
    figures, gap = [], True
    for number, (middle, left, right, longest) in enumerate(notes):
        found = text[left + 1 : right]
        if not found:
            continue
        where = f"Around {text[middle]!r}" if number % 2 == 0 else f"Around the gap between {text[middle - 1]!r} and {text[middle]!r}"
        better = len(found) > len(longest)
        stop = [i for i in (left, right) if 0 <= i < len(text)]
        figures.append(
            draw.row(
                f"{where}: {found!r}" + (", the longest so far" if better else ", not longer"),
                draw.cells(text, "grey", **{"red": stop, "green" if better else "blue": range(left + 1, right)}),
            )
        )
    letters = sorted(set(text))
    return answer, [
        draw.idea(
            "In a mirror, the text is read backwards **and** each letter is turned around. An `o` still looks like an `o`, but a `b` turns into a `d`. Many letters turn into nothing we can read.",
            "Checking every part of the text would be slow. Instead, start **in the middle** and grow: as long as the letter on the left is the mirror image of the one on the right, go one step out on both sides. Do that for every possible middle.",
            "A middle can be a letter, for texts of odd length, or the gap between two letters, for even length.",
        ),
        draw.section(
            "1. What the letters turn into",
            draw.table(["Letter", "In the mirror"], [[letter, MIRROR.get(letter, "nothing")] for letter in letters]),
            code='MIRROR = dict(zip("ilmotuvwxbdpq", "ilmotuvwxdbqp", strict=True))',
        ),
        draw.section(
            "2. Grow from every middle",
            *figures,
            draw.legend(green="The longest so far", blue="A mirror text", red="Doesn't fit any more"),
            draw.text("All the other middles give nothing, because already the first pair doesn't fit."),
            code=draw.block("for left, right in ((middle, middle), (middle - 1, middle)):"),
        ),
        draw.section("3. The answer", draw.code(f"return {answer!r}")),
        draw.cost("O(n²)", "`n` is the length of the text. There are about 2n middles, and from each one we can go out up to n / 2 steps.", "O(1)", "Only positions, and the longest text so far, are remembered."),
        draw.remember(
            "**The same from both sides → grow from the middle.**",
            "**Two kinds of middle:** a letter and a gap.",
            "**After the loop, both ends are one step too far.** That is why it is `left + 1`.",
        ),
    ]
