"""Slow but obviously correct. It must time out on the large cases."""


def budget_combinations(prices, budget):
    found = set()

    def spend(chosen, left):
        if left == 0:
            found.add(tuple(sorted(chosen)))
        for price in prices:
            if price <= left:
                spend([*chosen, price], left - price)

    spend([], budget)
    return [list(combination) for combination in sorted(found)]
