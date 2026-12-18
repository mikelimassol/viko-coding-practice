# Time O(n), space O(1).
def pair_within_budget(prices, budget):
    best = []
    low, high = 0, len(prices) - 1
    while low < high:
        total = prices[low] + prices[high]
        if total > budget:
            high -= 1
            continue
        # Only a higher total replaces the best, so the cheapest item wins a tie.
        if not best or total > sum(best):
            best = [prices[low], prices[high]]
        low += 1
    return best
