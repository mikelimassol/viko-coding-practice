# Time O(n log n), space O(n).
def convoy_count(length, boats):
    convoys = []
    # How far the slowest boat of the last convoy has to go, and its speed.
    distance, pace = 0, 1
    # From the boat that is nearest to the lock to the one that is furthest away.
    for position, speed in sorted(boats, reverse=True):
        remaining = length - position
        # The same as remaining / speed > distance / pace, but without rounding.
        if remaining * pace > distance * speed:
            convoys.append(1)
            distance, pace = remaining, speed
        else:
            convoys[-1] += 1
    return convoys
