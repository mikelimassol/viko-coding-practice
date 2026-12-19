import heapq


# Time O(squares * log(squares)), space O(squares).
def lowest_flood_crossing(depths):
    deepest = safest_depth(depths)
    return [deepest, shortest_crossing(depths, deepest)]


def neighbours(depths, row, column):
    for r, c in (
        (row - 1, column),
        (row + 1, column),
        (row, column - 1),
        (row, column + 1),
    ):
        if 0 <= r < len(depths) and 0 <= c < len(depths[0]):
            yield r, c


def safest_depth(depths):
    # Always go on with the square that can be reached through the shallowest water.
    waiting = [(line[0], row, 0) for row, line in enumerate(depths)]
    heapq.heapify(waiting)
    seen = {(row, 0) for row in range(len(depths))}
    while True:
        deepest, row, column = heapq.heappop(waiting)
        if column == len(depths[0]) - 1:
            return deepest
        for r, c in neighbours(depths, row, column):
            if (r, c) not in seen:
                seen.add((r, c))
                heapq.heappush(waiting, (max(deepest, depths[r][c]), r, c))


def shortest_crossing(depths, deepest):
    # Now that the depth is known, only the number of squares matters.
    current = [(row, 0) for row, line in enumerate(depths) if line[0] <= deepest]
    seen = set(current)
    squares = 1
    while True:
        following = []
        for row, column in current:
            if column == len(depths[0]) - 1:
                return squares
            for r, c in neighbours(depths, row, column):
                if (r, c) not in seen and depths[r][c] <= deepest:
                    seen.add((r, c))
                    following.append((r, c))
        current = following
        squares += 1
