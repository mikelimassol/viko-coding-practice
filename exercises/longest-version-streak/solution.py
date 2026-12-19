# Time O(n), space O(n).
def longest_version_streak(versions):
    stored = set(versions)
    best = []
    for first in stored:
        # Count only from the start of a streak, so each version is visited twice at most.
        if first - 1 in stored:
            continue
        last = first
        while last + 1 in stored:
            last += 1
        if not best or (last - first, last) > (best[1] - best[0], best[1]):
            best = [first, last]
    return best
