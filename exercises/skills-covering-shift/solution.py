# Time O(n), space O(number of required skills).
def skills_covering_shift(on_call, required):
    missing = dict(required)
    still_needed = sum(required.values())
    best = []
    first = 0
    for last, skill in enumerate(on_call):
        if skill in missing:
            # Below zero means more people than needed.
            if missing[skill] > 0:
                still_needed -= 1
            missing[skill] -= 1
        while still_needed == 0:
            if not best or last - first < best[1] - best[0]:
                best = [first, last]
            leaving = on_call[first]
            if leaving in missing:
                missing[leaving] += 1
                if missing[leaving] > 0:
                    still_needed += 1
            first += 1
    return best
