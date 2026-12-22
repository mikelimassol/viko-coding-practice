def dry_run(beads, shortest):
    answer, notes = trace(lambda: mirror_segments(beads, shortest), "if piece == piece[::-1]:", see=lambda now: (list(now.pieces), now.piece, now.start, now.end))
    first = [
        draw.row(
            f"{piece}: backwards it is {piece[::-1]}" + (", the same" if piece == piece[::-1] else ", so it is no mirror"),
            draw.cells(beads, "grey", **{"green" if piece == piece[::-1] else "red": range(start, end)}),
        )
        for pieces, piece, start, end in notes
        if not pieces
    ]
    ways = [tuple(way) for way in answer]
    steps = []
    for pieces, piece, _, end in notes:
        if piece != piece[::-1]:
            continue
        way = (*pieces, piece)
        done = end == len(beads)
        alive = any(other[: len(way)] == way for other in ways)
        steps.append((pieces, draw.cell(piece, "green" if done else "blue" if alive else "red", note="end" if done else "")))
    return answer, [
        draw.idea(
            "Cut the string into pieces that read the same from both sides. The first piece can have several lengths. For each one that is a mirror, the **rest of the string is the same problem again**, only shorter.",
            "Try one length, cut the rest, then take the piece away and try the next length. This is called **backtracking**.",
        ),
        draw.section(
            "1. Which pieces can come first?",
            *first,
            draw.legend(green="A mirror", red="No mirror"),
            draw.text(f"A piece has at least {shortest} bead{'s' if shortest > 1 else ''}. `piece[::-1]` is the piece backwards."),
            code="for end in range(start + shortest, len(beads) + 1):\n    piece = beads[start:end]\n    if piece == piece[::-1]:",
        ),
        draw.section(
            "2. Cut the rest in the same way",
            draw_choices("Each way down to a green box is one answer", steps),
            draw.legend(green="The string is used up", blue="Cut the rest", **({"red": "The rest can't be cut"} if any(box["tone"] == "red" for _, box in steps) else {})),
            code="pieces.append(piece)\ncut(end)\npieces.pop()",
        ),
        draw.section("3. The answer", draw.code(f"return {answer}")),
        draw.cost("O(n × 2ⁿ)", "`n` is the number of beads. Between any two beads there can be a cut or not, so there can be 2 × 2 × 2 … ways. Checking and copying the pieces takes up to `n` steps for each.", "O(n)", "The pieces of the way we are on. The answers come on top."),
        draw.remember(
            "**All ways to cut a string → choose the first piece, then solve the rest.**",
            "**Go on only with a piece that fits.** That saves most of the work.",
            "**Undo the choice** (`pop`) before the next one.",
        ),
    ]
