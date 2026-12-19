# Time O(n), space O(n).
def trading_with_rest_days(prices, rest):
    # The highest profit after each day, with no clock in the shop.
    without = [0]
    # The highest profit with a clock in the shop.
    holding = -prices[0]
    for day in range(1, len(prices)):
        sold = holding + prices[day]
        # For a clock bought today, the last sale was before the rest days.
        before = without[day - rest - 1] if day > rest else 0
        holding = max(holding, before - prices[day])
        without.append(max(without[-1], sold))
    return without[-1]
