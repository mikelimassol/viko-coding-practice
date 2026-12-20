"""Inputs only: the expected values come from solution.py."""

import random


def script(players, *lines):
    shown = str(players).replace("'", '"')
    return {"script": [f"raffle = RaffleDraw({shown})", *lines]}


def wins(number):
    return {"check": f"raffle.winner({number})"}


def fails(number):
    return {"raises": f"raffle.winner({number})"}


def all_numbers(counts):
    # Every number there is, and the ones just outside.
    players = [[f"p{place}", tickets] for place, tickets in enumerate(counts)]
    total = sum(counts)
    numbers = [wins(number) for number in range(1, total + 1)]
    return script(players, fails(0), *numbers, fails(total + 1))


def large_script(tickets, step):
    return {
        "script": [
            f"players = [[f'p{{n}}', {tickets}] for n in range(10_000)]",
            "raffle = RaffleDraw(players)",
            "total = sum(tickets for _, tickets in players)",
            f"drawn = [n * {step} % total + 1 for n in range(9_900)]",
            {"check": "[raffle.winner(number) for number in drawn][::97]"},
            {"check": "raffle.winner(total)"},
            {"raises": "raffle.winner(total + 1)"},
        ]
    }


def generate(seed):
    rng = random.Random(seed)
    billion = [["Dee", 1], ["Eli", 1_000_000_000]]
    samples = [
        script([["Ann", 3], ["Bob", 0], ["Cem", 2]], wins(3), wins(4)),
        {
            "script": [
                'raffle = RaffleDraw([["Dee", 1], ["Eli", 1_000_000_000]])',
                wins(1),
                wins(2),
                wins("1_000_000_001"),
            ]
        },
    ]
    small = [
        all_numbers([1]),
        all_numbers([4]),
        all_numbers([0, 2]),
        all_numbers([2, 0]),
        all_numbers([0, 0, 1, 0, 0, 2, 0]),
        all_numbers([1, 1, 1, 1]),
        script([["Ann", 2]], fails(-1), fails(0), fails(3), wins(2), wins(2)),
        script(billion, wins(500_000_000), fails(1_000_000_002)),
        # The same name twice is fine, because the numbers decide.
        script([["Kim", 1], ["Lou", 1], ["Kim", 1]], wins(1), wins(2), wins(3)),
        {
            "script": [
                'raffle = RaffleDraw([["Ann", 1]])',
                'other = RaffleDraw([["Bob", 2]])',
                wins(1),
                {"check": "other.winner(1)"},
                fails(2),
            ]
        },
    ]
    small += [
        all_numbers([rng.choice([0, 1, 2, 5]) for _ in range(rng.randint(2, 6))] + [1])
        for _ in range(8)
    ]
    large = [
        large_script("n * 7_919 % 1_000", 1_299_709),
        large_script("1_000_000_000 * (n % 3 == 0)", 982_451_653_777),
    ]
    return {"samples": samples, "small": small, "large": large}
