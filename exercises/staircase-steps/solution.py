# Time O(stairs * sizes), space O(stairs).
def staircase_steps(stairs, sizes, broken):
    broken = set(broken)
    # In how many ways each stair can be reached. The ground counts as one way.
    ways = [1] + [0] * stairs
    for stair in range(1, stairs + 1):
        if stair not in broken:
            ways[stair] = sum(ways[stair - size] for size in sizes if size <= stair)
    return ways[stairs]
