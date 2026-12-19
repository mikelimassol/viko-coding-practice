from heapq import heappop, heappush


# Time O((servers + links) * log links), space O(servers + links).
def network_latency(delays, links, start):
    following = [[] for _ in delays]
    for a, b, time in links:
        following[a].append((b, time))

    arrivals = [None] * len(delays)
    # Alerts on their way, the earliest one first.
    coming = [(0, start)]
    while coming:
        now, server = heappop(coming)
        if arrivals[server] is not None:
            # It got the alert earlier, over another link.
            continue
        arrivals[server] = now
        for other, time in following[server]:
            if arrivals[other] is None:
                heappush(coming, (now + delays[server] + time, other))
    return arrivals
