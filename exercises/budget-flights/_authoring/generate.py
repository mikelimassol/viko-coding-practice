"""Inputs only: the expected values come from solution.py."""

import random


def trip(flights, start, goal, max_stops):
    return {
        "flights": flights,
        "start": start,
        "goal": goal,
        "max_stops": max_stops,
    }


def generate(seed):
    rng = random.Random(seed)
    direct = ["Oslo", "Rome", 90]
    through_bern = [["Oslo", "Bern", 20], ["Bern", "Rome", 30]]
    through_nice = [["Bern", "Nice", 5], ["Nice", "Rome", 5]]
    cities = [direct, *through_bern, *through_nice]
    tie = [["Oslo", "Rome", 50], ["Oslo", "Bern", 25], ["Bern", "Rome", 25]]
    samples = [trip(cities, "Oslo", "Rome", 1), trip(tie, "Oslo", "Rome", 3)]
    small = [
        trip([], "Oslo", "Rome", 2),
        trip([], "Oslo", "Oslo", 0),
        trip(cities, "Bern", "Bern", 2),
        trip(cities, "Oslo", "Rome", 0),
        trip(cities, "Oslo", "Rome", 2),
        trip(cities, "Oslo", "Rome", 9),
        trip(cities, "Rome", "Oslo", 9),
        trip(through_bern, "Oslo", "Rome", 0),
        trip([direct, ["Oslo", "Rome", 70], ["Oslo", "Rome", 80]], "Oslo", "Rome", 0),
        trip([["A", "B", 1], ["B", "A", 1], ["B", "C", 9]], "A", "C", 4),
        # The cheapest way to D is too long for going on from there.
        trip(
            [["A", "B", 1], ["B", "D", 1], ["A", "D", 8], ["D", "E", 1]],
            "A",
            "E",
            1,
        ),
    ]
    for _ in range(14):
        names = "ABCDEF"[: rng.randint(3, 6)]
        flights = [
            [*rng.sample(names, k=2), rng.randint(1, 9)]
            for _ in range(rng.randint(4, 10))
        ]
        small.append(trip(flights, "A", names[-1], rng.randint(0, 4)))
    # Cheap flights to the next city, and dearer ones that skip a few.
    names = [f"City {n}" for n in rng.sample(range(1_000), k=300)]
    flights = [[a, b, 1] for a, b in zip(names, names[1:], strict=False)]
    while len(flights) < 5_000:
        i = rng.randrange(299)
        j = min(299, i + rng.randint(2, 12))
        back = rng.random() < 0.2
        a, b = (names[j], names[i]) if back else (names[i], names[j])
        flights.append([a, b, (j - i) * rng.randint(3, 9)])
    rng.shuffle(flights)
    large = [trip(flights, names[0], names[-1], 40)]
    return {"samples": samples, "small": small, "large": large}
