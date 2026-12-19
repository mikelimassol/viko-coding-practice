"""Slow but obviously correct. It must time out on the large cases."""


def demolition_order(length, buildings):
    if not buildings:
        return 0
    costs = []
    for number, (_, days) in enumerate(buildings):
        left = buildings[number - 1][0] if number > 0 else 0
        right = buildings[number + 1][0] if number + 1 < len(buildings) else length
        rest = buildings[:number] + buildings[number + 1 :]
        costs.append(days * (right - left) + demolition_order(length, rest))
    return min(costs)
