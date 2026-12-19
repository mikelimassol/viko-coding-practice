from collections import Counter


# Time O(n * colours), space O(colours).
def longest_uniform_run(bulbs, spares):
    counts = Counter()
    start = 0
    best = [0, 0]
    for end, colour in enumerate(bulbs, start=1):
        counts[colour] += 1
        # Keep the most common colour, and swap all the other bulbs.
        while end - start - max(counts.values()) > spares:
            counts[bulbs[start]] -= 1
            start += 1
        if end - start > best[1]:
            best = [start, end - start]
    return best
