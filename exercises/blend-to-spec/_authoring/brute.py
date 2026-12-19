"""Slow but obviously correct. It must time out on the large cases."""

from itertools import combinations


def blend_to_spec(essences, spec):
    fewest = list(range(len(spec)))
    for size in range(1, len(essences) + 1):
        for chosen in combinations(essences, size):
            blend = [max(strengths) for strengths in zip(*chosen)]
            if any(blend[note] > spec[note] for note in range(len(spec))):
                continue
            weak = [note for note in range(len(spec)) if blend[note] < spec[note]]
            if len(weak) < len(fewest):
                fewest = weak
    return fewest
