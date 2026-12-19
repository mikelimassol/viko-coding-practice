"""Slow but obviously correct. It must time out on the large cases."""


def network_latency(delays, links, start):
    arrivals = [None] * len(delays)
    arrivals[start] = 0
    changed = True
    while changed:
        changed = False
        for a, b, time in links:
            if arrivals[a] is None:
                continue
            arrival = arrivals[a] + delays[a] + time
            if arrivals[b] is None or arrival < arrivals[b]:
                arrivals[b] = arrival
                changed = True
    return arrivals
