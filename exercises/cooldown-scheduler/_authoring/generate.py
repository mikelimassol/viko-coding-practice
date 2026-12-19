"""Inputs only: the expected values come from solution.py."""

import random
from itertools import product
from string import ascii_lowercase


def generate(seed):
    rng = random.Random(seed)
    samples = [
        {"orders": ["soup", "soup", "soup", "rice"], "cooldown": 1},
        {"orders": ["tea", "pie", "pie", "tea"], "cooldown": 0},
    ]
    small = [
        {"orders": [], "cooldown": 3},
        {"orders": ["tea"], "cooldown": 20_000},
        {"orders": ["tea", "tea"], "cooldown": 0},
        {"orders": ["tea", "tea"], "cooldown": 4},
        {"orders": ["b", "a", "c"], "cooldown": 2},
        {"orders": ["b", "b", "a", "a", "c", "c"], "cooldown": 2},
        {"orders": ["a", "a", "a", "b", "b", "b"], "cooldown": 2},
        {"orders": ["b", "b", "b", "a", "c", "d", "e"], "cooldown": 1},
    ]
    for _ in range(14):
        orders = rng.choices("abcde", weights=[4, 3, 2, 1, 1], k=rng.randint(4, 14))
        small.append({"orders": orders, "cooldown": rng.randint(0, 4)})
    dishes = ["".join(letters) for letters in product(ascii_lowercase, repeat=3)]
    dishes = rng.sample(dishes, k=5_000)
    # All dishes are about equally popular, so the cook never has to wait.
    even = [dish for dish in dishes for _ in range(rng.randint(3, 5))][:20_000]
    # Some are far more popular, so the cook waits for their pans in the end.
    uneven = dishes[:1_500] * 7 + dishes
    rng.shuffle(even)
    rng.shuffle(uneven)
    large = [
        {"orders": even, "cooldown": 2_500},
        {"orders": uneven, "cooldown": 2_500},
    ]
    return {"samples": samples, "small": small, "large": large}
