# Time O(n), space O(n).
def longest_unique_session(pages):
    last_seen = {}
    start = best_start = best_length = 0
    for index, page in enumerate(pages):
        # A repeat only matters if it is inside the current run.
        if last_seen.get(page, -1) >= start:
            start = last_seen[page] + 1
        last_seen[page] = index
        if index - start + 1 > best_length:
            best_start, best_length = start, index - start + 1
    return pages[best_start : best_start + best_length]
