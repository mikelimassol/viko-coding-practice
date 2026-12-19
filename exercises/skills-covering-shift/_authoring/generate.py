"""Inputs only: the expected values come from solution.py."""

import random


def generate(seed):
    rng = random.Random(seed)
    samples = [
        {
            "on_call": ["cook", "nurse", "driver", "nurse", "nurse", "cook"],
            "required": {"nurse": 2, "driver": 1},
        },
        {"on_call": ["nurse", "cook"], "required": {"nurse": 2}},
    ]
    small = [
        {"on_call": ["cook"], "required": {"cook": 1}},
        {"on_call": ["cook"], "required": {"nurse": 1}},
        {"on_call": ["cook", "cook", "cook"], "required": {"cook": 1}},
        {"on_call": ["cook", "cook", "cook"], "required": {"cook": 3}},
        {"on_call": ["cook", "nurse", "medic"], "required": {"medic": 1, "cook": 1}},
        {
            "on_call": ["medic", "cook", "cook", "nurse", "cook", "medic", "nurse"],
            "required": {"medic": 1, "nurse": 1},
        },
    ]
    skills = ["cook", "nurse", "driver", "medic"]
    for _ in range(14):
        on_call = rng.choices(skills, k=rng.randint(6, 16))
        needed = rng.sample(skills, k=rng.randint(1, 3))
        required = {skill: rng.randint(1, 3) for skill in needed}
        small.append({"on_call": on_call, "required": required})
    # Pilots are so rare that every block with two of them is very long.
    on_call = rng.choices(skills, k=20_000)
    for position in (50, 10_000, 19_940):
        on_call[position] = "pilot"
    required = {"pilot": 2, "nurse": 1_000, "medic": 5}
    large = [{"on_call": on_call, "required": required}]
    return {"samples": samples, "small": small, "large": large}
