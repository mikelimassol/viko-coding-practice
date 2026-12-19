# Time O(n), space O(1).
def relay_reachability(ranges):
    last = len(ranges) - 1
    hops = 0
    # The furthest relay with this number of hops, and with one more.
    reached = 0
    further = 0
    for relay, distance in enumerate(ranges):
        if relay > reached:
            # All relays with this number of hops have had their turn.
            if further == reached:
                break
            hops += 1
            reached = further
        further = max(further, min(relay + distance, last))
    return [reached, hops]
