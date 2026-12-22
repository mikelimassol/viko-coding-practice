def dry_run(essences, spec):
    figures, blend = [draw.row("spec: what we want", draw.cells(spec, "blue", {i: f"note {i}" for i in range(len(spec))}))], [0] * len(spec)
    for number, essence in enumerate(essences):
        strong = [i for i, (strength, wanted) in enumerate(zip(essence, spec, strict=True)) if strength > wanted]
        if strong:
            i = strong[0]
            figures.append(draw.row(f"Essence {number}: note {i} is {essence[i]}, more than {spec[i]}. Leave it out", draw.cells(essence, "grey", red=strong)))
            continue
        blend = [max(pair) for pair in zip(blend, essence, strict=True)]
        figures.append(draw.row(f"Essence {number}: nothing is too strong, so use it", draw.cells(essence, "plain")))
        figures.append(draw.row("blend", draw.cells(blend, "amber", green=[i for i, wanted in enumerate(spec) if blend[i] == wanted])))
    answer = blend_to_spec(essences, spec)
    return answer, [
        draw.idea(
            "In a blend, the strongest value counts for each note. So values can only **go up** when we add an essence, never down.",
            "That makes the choice simple. An essence with even one note that is too strong can never be used. All the others can't do any harm, so use **all of them**. This is called **greedy**: take everything that is safe, and never think about it again.",
        ),
        draw.section(
            "1. Use every essence that is not too strong",
            *figures,
            draw.legend(green="Exactly right", amber="Still too weak", red="Too strong"),
            code=draw.block("for essence in essences:"),
        ),
        draw.section(
            "2. Which notes are too weak?",
            draw.text("All the notes are right, so the list is empty." if not answer else f"Even with every essence that is allowed, note{'s' if len(answer) > 1 else ''} {' and '.join(map(str, answer))} can't be reached."),
            draw.code(f"return {answer}"),
            code="return [note for note, wanted in enumerate(spec) if blend[note] < wanted]",
        ),
        draw.cost("O(e × n)", "`e` is the number of essences and `n` the number of notes. Each value is looked at once or twice.", "O(n)", "One value for each note of the blend."),
        draw.remember(
            "**Can a choice ever do harm? If not, always take it.** That is the greedy idea.",
            "**First rule out what is never allowed.**",
            "**No need to try all the groups** of essences. There would be 2 × 2 × 2 … of them.",
        ),
    ]
