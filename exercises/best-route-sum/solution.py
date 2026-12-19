# Time O(n), space O(depth).
def best_route_sum(centre):
    best = None

    def best_way_down(station):
        # The highest profit of going down from here, this station included.
        nonlocal best
        ways = [
            best_way_down(following)
            for following in (station.left, station.right)
            if following is not None
        ]
        if ways:
            # Routes whose highest station is this one: down one side, or both.
            total = station.val + max(max(ways), sum(ways))
            best = total if best is None else max(best, total)
        return station.val + max([0, *ways])

    if centre is not None:
        best_way_down(centre)
    return best
