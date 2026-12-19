# Time O(n), space O(1).
def best_single_trade(prices):
    best = None
    most = 0
    cheapest_day = 1
    for day, price in enumerate(prices, start=1):
        cheapest = prices[cheapest_day - 1]
        if price <= cheapest:
            # For the same price, a later day keeps the grain for a shorter time.
            cheapest_day = day
        elif price - cheapest > most:
            most = price - cheapest
            best = [cheapest_day, day]
    return best
