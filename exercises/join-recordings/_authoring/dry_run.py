def dry_run(clips):
    answer, steps = trace(lambda: join_recordings(clips), "if recordings and start <= recordings[-1][1]:", "return recordings")
    ordered = sorted(clips)
    names = [f"{a}–{b}" for a, b in ordered]
    figures = []
    for at, now in enumerate(steps[:-1]):
        after = steps[at + 1].recordings
        joins = bool(now.recordings) and now.start <= now.recordings[-1][1]
        if not now.recordings:
            why = "is the first clip, so it starts a recording"
        elif joins:
            why = f"starts at {now.start}, not later than {now.recordings[-1][1]}, the end so far: it belongs to this recording"
        else:
            why = f"starts at {now.start}, after {now.recordings[-1][1]}, the end so far: a new recording"
        figures.append(draw.row(f"{names[at]} {why}", draw.cells(names, "grey", blue=range(at), amber=[at])))
        figures.append(draw.row("recordings", [draw.cell(f"{a}–{b}", "green" if i == len(after) - 1 else "plain", note=f"{n} clip{'s' if n > 1 else ''}") for i, (a, b, n) in enumerate(after)]))
    return answer, [
        draw.idea(
            "Clips that overlap or touch belong to one recording. Comparing every clip with every other one is slow and messy.",
            "**Sort them by their start** first. Then a clip can only join the **latest** recording: all the others ended before this recording even began.",
        ),
        draw.section(
            "1. Go through the clips by their start",
            *figures,
            draw.legend(amber="This clip", blue="Done", green="The latest recording", grey="Still to come"),
            draw.text("The end becomes the larger of the two ends. A short clip can lie completely inside the recording, and then the end must not move back."),
            code=draw.block("for start, end in sorted(clips):"),
        ),
        draw.section("2. The answer", draw.text("Each recording is `[start, end, number of clips]`."), draw.code(f"return {answer}")),
        draw.cost("O(n log n)", "`n` is the number of clips. Sorting is the slowest step, and then each clip is looked at once.", "O(n)", "The sorted copy, and the recordings."),
        draw.remember(
            "**Join overlapping intervals → sort by the start,** then compare with the last one only.",
            "**Use `max` for the end.** The latest start doesn't have to have the latest end.",
            "**Touching counts here:** `<=` and not `<`.",
        ),
    ]
