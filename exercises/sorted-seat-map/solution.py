from bisect import bisect_right


# Time O(r log s) for each customer, with r rows of s seats. Space O(1).
def sorted_seat_map(prices, customers):
    choices = []
    for budget, rows in customers:
        seats = 0
        affordable = len(prices[0])
        for row in prices[:rows]:
            # Nobody can afford more seats here than in the cheaper row before.
            affordable = bisect_right(row, budget, 0, affordable)
            if affordable == 0:
                break
            seats += affordable
        choices.append(seats)
    return choices
