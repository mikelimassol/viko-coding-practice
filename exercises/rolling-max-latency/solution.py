from collections import deque


# Time O(n), space O(n).
def rolling_max_latency(readings, window):
    # Readings that can still be the highest: each is later and lower than the last.
    candidates = deque()
    highest = []
    for second, latency in readings:
        while candidates and candidates[-1][1] <= latency:
            candidates.pop()
        candidates.append((second, latency))
        while second - candidates[0][0] >= window:
            candidates.popleft()
        highest.append(candidates[0][1])
    return highest
