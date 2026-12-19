"""Slow but obviously correct. It must time out on the large cases."""


def relay_reachability(ranges):
    hops = {0: 0}
    for relay in range(len(ranges)):
        if relay not in hops:
            break
        for distance in range(1, ranges[relay] + 1):
            following = relay + distance
            if following < len(ranges):
                through_here = hops[relay] + 1
                hops[following] = min(hops.get(following, through_here), through_here)
    last = max(hops)
    return [last, hops[last]]
