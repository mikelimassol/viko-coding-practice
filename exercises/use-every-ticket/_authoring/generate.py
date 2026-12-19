"""Inputs only: the expected values come from solution.py."""

import random
from itertools import pairwise


def won(tickets, start):
    return {"tickets": tickets, "start": start}


def along(trip):
    return [[origin, destination] for origin, destination in pairwise(trip)]


def random_tickets(rng, cities, count):
    # A trip always exists, because the tickets are taken from one.
    tickets = along(rng.choices(cities, k=count + 1))
    start = tickets[0][0]
    rng.shuffle(tickets)
    return tickets, start


def generate(seed):
    rng = random.Random(seed)
    samples = [
        won(
            [
                ["bern", "rome"],
                ["rome", "bern"],
                ["bern", "oslo"],
                ["rome", "bern"],
                ["bern", "rome"],
            ],
            "bern",
        ),
        won([["bern", "rome"], ["bern", "oslo"]], "bern"),
    ]
    small = [
        won([["a", "b"]], "a"),
        won([["a", "b"]], "b"),
        won([["a", "b"]], "c"),
        won([["a", "a"]], "a"),
        won([["a", "a"], ["a", "a"], ["a", "b"]], "a"),
        won([["b", "c"], ["a", "b"]], "a"),
        # One ticket is left over, and it can't be reached.
        won([["a", "b"], ["c", "d"]], "a"),
        won([["a", "b"], ["b", "a"], ["c", "c"]], "a"),
        won([["a", "b"], ["a", "b"]], "a"),
        won([["a", "b"], ["b", "a"], ["a", "b"]], "a"),
        # A round trip that begins in another city.
        won([["a", "b"], ["b", "c"], ["c", "a"]], "b"),
        # Two dead ends.
        won([["a", "b"], ["a", "c"], ["c", "a"], ["a", "d"]], "a"),
        # One city's name is the beginning of another one.
        won([["a", "ab"], ["ab", "a"], ["a", "b"], ["b", "a"]], "a"),
    ]
    for number in range(16):
        tickets, start = random_tickets(rng, "abcd", rng.randint(4, 8))
        if number % 4 == 0:
            tickets[0] = ["b", "a"]
        small.append(won(tickets, start))
    letters = "abcdefghijklmnopqrstuvwxyz"
    cities = [a + b + c for a in letters for b in letters for c in "aeiou"]
    many, many_start = random_tickets(rng, rng.sample(cities, k=2_000), 10_000)
    # Few cities with very many tickets each.
    few, few_start = random_tickets(rng, rng.sample(cities, k=12), 10_000)
    large = [won(many, many_start), won(few, few_start)]
    return {"samples": samples, "small": small, "large": large}
