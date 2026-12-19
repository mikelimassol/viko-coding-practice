# Time O(essences * notes), space O(notes).
def blend_to_spec(essences, spec):
    blend = [0] * len(spec)
    for essence in essences:
        # One note that is too strong spoils every blend. All the others only help.
        if all(strength <= wanted for strength, wanted in zip(essence, spec)):
            blend = [max(pair) for pair in zip(blend, essence)]
    return [note for note, wanted in enumerate(spec) if blend[note] < wanted]
