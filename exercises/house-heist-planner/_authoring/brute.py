"""Slow but obviously correct. It must time out on the large cases."""


def house_heist_planner(amounts, circle):
    houses = len(amounts)

    def visit(house, taken):
        if house == houses:
            return sum(amounts[number] for number in taken)
        best = visit(house + 1, taken)
        next_to_last = house - 1 in taken
        closes_circle = circle and houses > 1 and house == houses - 1 and 0 in taken
        if not next_to_last and not closes_circle:
            best = max(best, visit(house + 1, taken | {house}))
        return best

    return visit(0, frozenset())
