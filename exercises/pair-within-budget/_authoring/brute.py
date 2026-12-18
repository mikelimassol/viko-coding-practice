"""Slow but obviously correct. It must time out on the large cases."""


def pair_within_budget(prices, budget):
    best = []
    for i in range(len(prices)):
        for j in range(i + 1, len(prices)):
            pair = [prices[i], prices[j]]
            if sum(pair) > budget:
                continue
            if not best or (-sum(pair), pair) < (-sum(best), best):
                best = pair
    return best
