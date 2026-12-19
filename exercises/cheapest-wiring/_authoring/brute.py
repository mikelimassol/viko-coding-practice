"""Slow but obviously correct. It must time out on the large cases."""


from itertools import combinations


def cheapest_wiring(buildings, existing, offers):
    best = None
    for count in range(len(offers) + 1):
        for taken in combinations(offers, count):
            cost = sum(offer[2] for offer in taken)
            cables = existing + [offer[:2] for offer in taken]
            if connected(buildings, cables) and (best is None or cost < best):
                best = cost
    return best


def connected(buildings, cables):
    reached = {0}
    for _ in range(buildings):
        for a, b in cables:
            if a in reached or b in reached:
                reached |= {a, b}
    return len(reached) == buildings
