from bisect import bisect_right


# Time O(n log n), space O(n).
def longest_rising_trend(prices):
    # The lowest price with which a trend of 1 day, 2 days and so on can end.
    ends = []
    for price in prices:
        # It can follow every trend that ends at the same price or lower.
        length = bisect_right(ends, price)
        if length == len(ends):
            ends.append(price)
        else:
            ends[length] = price
    return len(ends)
