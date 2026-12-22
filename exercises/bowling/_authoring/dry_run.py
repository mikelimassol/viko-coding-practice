def dry_run(script):
    answer = []
    for step in play(script, answer):
        game = step.names.get("game")
    rows, total = [], 0
    for frame in game.frames:
        kind = "strike" if frame.is_strike() else "spare" if frame.is_spare() else "open"
        score = frame.score(game.next_throws(frame.idx))
        total += score
        rows.append([frame.idx + 1, " + ".join(map(str, frame.throws)), kind, score, total])
    # A short game of our own shows the bonuses, which these samples don't have.
    show = BowlingGame()
    for pins in [10, 7, 3, 4, 2] + [0] * 14:
        show.roll(pins)
    strike, spare, plain = show.frames[:3]
    return answer, [
        draw.idea(
            "A game has 10 **frames**. In each, you have two throws to knock down 10 pins. The score is the number of pins, plus a bonus:",
            "- **Strike** (all 10 with the first throw): add the next **two** throws.\n- **Spare** (all 10 with both throws): add the next **one** throw.\n- **Open** (some pins left): no bonus.",
            "The bonus depends on throws that come later. So the solution first stores all the throws in their frames, and adds up the score only at the end.",
        ),
        draw.section(
            "1. Put every throw into its frame",
            draw.text("A throw goes to the current frame. The frame is over after a strike or two throws, and then `current_frame_idx` moves on. Here that takes 20 throws for 10 frames."),
            draw.row(
                "The frames",
                [draw.cell(" ".join(map(str, frame.throws)), "blue", note=f"frame {frame.idx + 1}") for frame in game.frames],
            ),
            code=draw.block("def roll(self, pins):"),
        ),
        draw.section(
            "2. Add up the frames",
            draw.table(["Frame", "Throws", "Kind", "Score", "Total"], rows),
            draw.code(f"game.score() = {answer[0]}"),
            code="return sum(frame.score(self.next_throws(frame.idx))\n           for frame in self.frames)",
        ),
        draw.section(
            "3. How a bonus works",
            draw.text("There is no strike or spare in this sample, so here is the start of another game: 10, then 7 and 3, then 4 and 2."),
            draw.row("Strike: the next two throws count again", draw.cells([10, 7, 3, 4, 2], "grey", blue=[0], green=[1, 2]), result=f"10 + 7 + 3 = {strike.score(show.next_throws(0))}"),
            draw.row("Spare: the next throw counts again", draw.cells([10, 7, 3, 4, 2], "grey", blue=[1, 2], green=[3]), result=f"7 + 3 + 4 = {spare.score(show.next_throws(1))}"),
            draw.row("Open: only its own pins", draw.cells([10, 7, 3, 4, 2], "grey", blue=[3, 4]), result=f"4 + 2 = {plain.score(show.next_throws(2))}"),
            draw.legend(blue="The frame itself", green="Bonus", grey="Doesn't count here"),
            code=draw.block("def score(self, next_throws):"),
        ),
        draw.cost("O(1)", "A game has at most 21 throws, so the work never grows. With `f` frames, this version would take `O(f²)`, because every frame collects all the throws after it.", "O(1)", "At most 21 throws are stored."),
        draw.remember(
            "**Store first, score later,** because a bonus needs throws from the future.",
            "**Strike: two more throws. Spare: one more throw.**",
            "**The tenth frame is special:** after a strike or a spare you get extra throws, kept in `bonus_throws`.",
        ),
    ]
