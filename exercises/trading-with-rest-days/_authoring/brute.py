"""Slow but obviously correct. It must time out on the large cases."""


def trading_with_rest_days(prices, rest):
    best = 0
    for buy in range(len(prices)):
        for sell in range(buy + 1, len(prices)):
            if prices[sell] > prices[buy]:
                later = trading_with_rest_days(prices[sell + rest + 1 :], rest)
                best = max(best, prices[sell] - prices[buy] + later)
    return best
