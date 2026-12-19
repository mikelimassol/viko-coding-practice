"""Inputs only: the expected values come from solution.py."""

import random


def random_team(rng, levels, jobs):
    # A person as (job, left, right), or None.
    if levels == 0 or rng.random() < 0.15:
        return None
    left, right = (random_team(rng, levels - 1, jobs) for _ in range(2))
    return (rng.randint(1, jobs), left, right)


def full_team(rng, levels, jobs):
    if levels == 0:
        return None
    left, right = (full_team(rng, levels - 1, jobs) for _ in range(2))
    return (rng.randint(1, jobs), left, right)


def people(node):
    if node is None:
        return []
    return [node, *people(node[1]), *people(node[2])]


def tree(top):
    values = []
    level = [top]
    while any(level):
        values += [node and node[0] for node in level]
        level = [child for node in level if node for child in node[1:]]
    while values and values[-1] is None:
        values.pop()
    return {"$tree": values}


def charts(company, team):
    return {"company": {"$tree": company}, "team": {"$tree": team}}


def generate(seed):
    rng = random.Random(seed)
    samples = [
        charts([1, 2, 2, 3, None, 3, None, None, None, 4], [2, 3]),
        charts([5, 6, 5, 6, 6, 6, 6], [6]),
    ]
    small = [
        charts([], [1]),
        charts([1], [1]),
        charts([1], [2]),
        charts([1, 2], [1]),
        charts([1, 2], [1, None, 2]),
        charts([1, 2, 3], [1, 2, 3]),
        charts([1, 2, 3], [1, 2, 3, 4]),
        # 2 is the end of 12, and 1 the beginning.
        charts([12, 12, 2], [2]),
        charts([1, 12, 1], [1]),
        # The same jobs from left to right, in other positions.
        charts([1, 2, None, 3], [1, 2, 3]),
        charts([4, 4, None, 4, None, 4], [4, 4]),
        charts([4, 4, 4, 4, 4, 4, 4], [4, 4, 4]),
    ]
    for _ in range(14):
        company = (1, random_team(rng, 5, 2), random_team(rng, 5, 2))
        # Mostly small teams, because large ones are found only once.
        chosen = rng.choice(sorted(people(company), key=lambda p: len(people(p)))[:12])
        small.append({"company": tree(company), "team": tree(chosen)})
    # A long line of managers above a large team.
    best = full_team(rng, 12, 1_000)
    company = (7, best, best)
    for _ in range(380):
        company = rng.choice([(7, company, None), (7, None, company)])
    large = [{"company": tree(company), "team": tree(best)}]
    return {"samples": samples, "small": small, "large": large}
