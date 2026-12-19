# Time O(n), space O(1).
def strongest_multiplier_run(multipliers):
    # The highest and the lowest score of a run that ends here, each with its length.
    # A negative multiplier turns the lowest score into the highest one.
    high = low = (1, 0)
    best = None
    for multiplier in multipliers:
        options = [
            (multiplier, 1),
            (high[0] * multiplier, high[1] + 1),
            (low[0] * multiplier, low[1] + 1),
        ]
        # Of two equal scores, the shorter run is always the better one.
        high = min(options, key=lambda run: (-run[0], run[1]))
        low = min(options)
        if best is None or (-high[0], high[1]) < (-best[0], best[1]):
            best = high
    return list(best)
