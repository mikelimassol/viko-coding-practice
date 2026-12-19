"""Slow but obviously correct. It must time out on the large cases."""


def strongest_multiplier_run(multipliers):
    best = None
    for start in range(len(multipliers)):
        score = 1
        for end in range(start, len(multipliers)):
            score *= multipliers[end]
            rounds = end - start + 1
            if best is None or (score, -rounds) > (best[0], -best[1]):
                best = [score, rounds]
    return best
