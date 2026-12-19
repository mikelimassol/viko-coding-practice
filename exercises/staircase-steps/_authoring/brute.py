"""Slow but obviously correct. It must time out on the large cases."""


def staircase_steps(stairs, sizes, broken):
    def climb(stair):
        if stair == stairs:
            return 1
        ways = 0
        for size in sizes:
            following = stair + size
            if following <= stairs and following not in broken:
                ways += climb(following)
        return ways

    return climb(0)
