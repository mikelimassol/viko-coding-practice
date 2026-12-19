"""Slow but obviously correct. It must time out on the large cases."""


def best_route_sum(centre):
    totals = []
    waiting = [centre]
    while waiting:
        station = waiting.pop()
        if station is None:
            continue
        left = ways_down(station.left)
        right = ways_down(station.right)
        totals += [station.val + way for way in left + right]
        if left and right:
            totals.append(station.val + max(left) + max(right))
        totals = [max(totals)] if totals else []
        waiting += [station.left, station.right]
    return totals[0] if totals else None


def ways_down(station):
    ways = []
    waiting = [(station, 0)]
    while waiting:
        station, total = waiting.pop()
        if station is not None:
            total += station.val
            ways.append(total)
            waiting += [(station.left, total), (station.right, total)]
    return ways
