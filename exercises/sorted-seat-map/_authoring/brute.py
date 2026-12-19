"""Slow but obviously correct. It must time out on the large cases."""


def sorted_seat_map(prices, customers):
    choices = []
    for budget, rows in customers:
        seats = 0
        for row in prices[:rows]:
            for price in row:
                if price <= budget:
                    seats += 1
        choices.append(seats)
    return choices
