"""Slow but obviously correct. It must time out on the large cases."""


def longest_rising_trend(prices):
    # The longest trend that ends on each day.
    longest = []
    for day, price in enumerate(prices):
        best = 0
        for earlier in range(day):
            if prices[earlier] <= price and longest[earlier] > best:
                best = longest[earlier]
        longest.append(best + 1)
    return max(longest, default=0)
