def dry_run(songs, first, last):
    def values(node):
        found = []
        while node:
            found.append(node.val)
            node = node.next
        return found

    start = values(songs)
    end = min(last, len(start) - 1)
    answer, steps = trace(
        lambda: reverse_playlist(songs, first, last),
        "song = moved_back.next",
        "return front.next",
        see=lambda now: SimpleNamespace(line=now.line, all=values(now.front.next), back=now.moved_back.val, song=now.moved_back.next.val if now.moved_back.next else None),
    )
    figures = []
    for now, after in zip(steps, steps[1:]):
        figures.append(
            draw.row(
                f"Move {now.song} to position {first}",
                draw.cells(after.all, "grey", {after.all.index(now.back): "moved_back"}, blue=range(first, end + 1), green=[first]),
                joiner="→",
            )
        )
    return answer, [
        draw.idea(
            f"Turn around the songs from position {first} to {last}, and leave the others alone. In a **linked list**, each song only knows the next one, so we change these links.",
            f"The first song of the part, {start[first]}, will end up last. So let it stand, and move each song behind it to the start of the part. When all of them have moved, the part is turned around.",
        ),
        draw.section(
            "1. Walk to the part",
            draw.row(
                f"before stops just in front of position {first}",
                draw.cells(["front", *start], "grey", {first: "before", first + 1: "moved_back"}, blue=range(first + 1, end + 2)),
                joiner="→",
            ),
            draw.legend(blue="The part to turn", grey="Stays as it is"),
            draw.text("`front` is an extra node. With it, there is always a node before the part, even if it starts at position 0."),
            code=draw.block("for _ in range(first):"),
        ),
        draw.section(
            "2. Move the songs one by one",
            *figures,
            draw.legend(green="Just moved", blue="The part", grey="Not touched"),
            *([draw.text(f"The list ends before position {last}, so the loop stops early.")] if last > len(start) - 1 else []),
            code=draw.block("for _ in range(last - first):"),
        ),
        draw.section("3. The answer", draw.code("return " + " → ".join(map(str, values(answer))))),
        draw.cost("O(n)", "`n` is the number of songs. We walk to the part once and move each of its songs once.", "O(1)", "Only links are changed."),
        draw.remember(
            "**Turn a part: move the next one to the front of the part, again and again.**",
            "**Three links for each move.** Draw them on paper before you write the code.",
            "**An extra node in front** removes the special case for position 0.",
        ),
    ]
