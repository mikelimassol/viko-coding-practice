"""Slow but obviously correct. It must time out on the large cases."""


from itertools import combinations


def cancel_fewest_bookings(bookings, cleaning):
    for cancelled in range(len(bookings) + 1):
        for kept in combinations(sorted(bookings), len(bookings) - cancelled):
            if all(
                kept[i][1] + cleaning <= kept[i + 1][0] for i in range(len(kept) - 1)
            ):
                return cancelled
    return 0
