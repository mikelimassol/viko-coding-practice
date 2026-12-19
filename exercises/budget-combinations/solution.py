# Time grows with the number of combinations that stay within the budget.
# Space O(budget) besides the result, for the combination being built.
def budget_combinations(prices, budget):
    prices = sorted(set(prices))
    found = []
    chosen = []

    def extend(first, left):
        # Adds prices from position first on, so that they never go down.
        for position in range(first, len(prices)):
            price = prices[position]
            if price > left:
                # All later prices are too high as well.
                return
            chosen.append(price)
            if price == left:
                found.append(chosen.copy())
            else:
                extend(position, left - price)
            chosen.pop()

    extend(0, budget)
    return found
