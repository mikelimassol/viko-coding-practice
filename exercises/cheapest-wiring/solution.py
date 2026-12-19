# Time O((buildings + existing + offers) * log), space O(buildings + offers).
def cheapest_wiring(buildings, existing, offers):
    # Each building points to another one in its group, or to itself at the top.
    above = list(range(buildings))

    def top(building):
        while above[building] != building:
            # Shortens the way for the next time.
            above[building] = above[above[building]]
            building = above[building]
        return building

    groups = buildings
    total = 0
    free = [(a, b, 0) for a, b in existing]
    for a, b, cost in free + sorted(offers, key=lambda offer: offer[2]):
        a, b = top(a), top(b)
        # The cheapest cable that joins two groups is always worth taking.
        if a != b:
            above[a] = b
            groups -= 1
            total += cost
    return total if groups == 1 else None
