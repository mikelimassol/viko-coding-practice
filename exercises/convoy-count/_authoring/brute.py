"""Slow but obviously correct. It must time out on the large cases."""

from fractions import Fraction


def convoy_count(length, boats):
    arrivals = []
    for position, _ in boats:
        # A boat arrives when the slowest of all the boats up to it does.
        arrivals.append(
            max(
                Fraction(length - other, speed)
                for other, speed in boats
                if other >= position
            )
        )
    return [arrivals.count(arrival) for arrival in sorted(set(arrivals))]
