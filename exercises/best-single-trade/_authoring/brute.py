"""Slow but obviously correct. It must time out on the large cases."""


def best_single_trade(prices):
    best = None
    most = 0
    for sell in range(len(prices)):
        for buy in reversed(range(sell)):
            if prices[sell] - prices[buy] > most:
                most = prices[sell] - prices[buy]
                best = [buy + 1, sell + 1]
    return best
