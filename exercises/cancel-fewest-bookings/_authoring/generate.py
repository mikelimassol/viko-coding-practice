"""Inputs only: the expected values come from solution.py."""

import random


def hall(bookings, cleaning):
    return {"bookings": bookings, "cleaning": cleaning}


def random_bookings(rng, count, latest, longest):
    bookings = []
    for _ in range(count):
        start = rng.randint(0, latest - longest)
        bookings.append([start, start + rng.randint(1, longest)])
    return bookings


def generate(seed):
    rng = random.Random(seed)
    samples = [
        hall([[0, 60], [60, 90], [50, 70]], 0),
        hall([[0, 60], [60, 90], [100, 120]], 10),
    ]
    small = [
        hall([], 5),
        hall([[3, 9]], 1_000),
        hall([[3, 9], [3, 9], [3, 9]], 0),
        hall([[0, 5], [5, 10], [10, 15]], 0),
        hall([[0, 5], [5, 10], [10, 15]], 1),
        hall([[0, 5], [10, 15], [20, 25]], 5),
        hall([[0, 100], [1, 5], [6, 10], [11, 20]], 1),
        # The shortest booking is not the best one to keep.
        hall([[0, 10], [9, 12], [11, 20]], 0),
        hall([[0, 4], [1, 6], [5, 9], [7, 12], [10, 14]], 0),
    ]
    for _ in range(16):
        bookings = random_bookings(rng, rng.randint(4, 10), 60, 20)
        small.append(hall(bookings, rng.choice([0, 1, 3, 8])))
    # Short bookings, and long ones that overlap with thousands of others.
    large = [
        hall(random_bookings(rng, 12_000, 1_000_000, longest), 15)
        for longest in (300, 500_000)
    ]
    return {"samples": samples, "small": small, "large": large}
