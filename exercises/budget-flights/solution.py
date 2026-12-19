# Time O(max_stops * flights), space O(cities).
def budget_flights(flights, start, goal, max_stops):
    if start == goal:
        return [0, 0]
    best = None
    # The lowest price to each city with the flights taken so far.
    prices = {start: 0}
    for count in range(1, max_stops + 2):
        # Reads the old prices only, so that each round adds one flight, not more.
        cheaper = dict(prices)
        for a, b, price in flights:
            if a in prices:
                total = prices[a] + price
                if b not in cheaper or total < cheaper[b]:
                    cheaper[b] = total
        prices = cheaper
        # With more flights, a trip has to be really cheaper.
        if goal in prices and (best is None or prices[goal] < best[0]):
            best = [prices[goal], count]
    return best
