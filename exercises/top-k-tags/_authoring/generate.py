"""Inputs only: the expected values come from solution.py."""

import random


def generate(seed):
    rng = random.Random(seed)
    samples = [
        {"posts": [["python", "api"], ["python", "sql"], ["sql", "python"]], "k": 2},
        {"posts": [["css", "css", "css"], ["html"], ["html", "api"]], "k": 2},
    ]
    small = [
        {"posts": [], "k": 3},
        {"posts": [[], []], "k": 1},
        {"posts": [["go"]], "k": 5},
        {"posts": [["b", "a"], ["c"]], "k": 2},
        {"posts": [["a", "a", "a"], ["b"], ["b"]], "k": 1},
    ]
    words = ["api", "aws", "css", "go", "html", "java", "rust", "sql"]
    for _ in range(14):
        posts = [rng.choices(words, k=rng.randint(0, 4)) for _ in range(rng.randint(1, 8))]
        small.append({"posts": posts, "k": rng.randint(1, 6)})
    posts = [[f"t{rng.randrange(12_000)}" for _ in range(5)] for _ in range(6_000)]
    large = [{"posts": posts, "k": 1_000}]
    return {"samples": samples, "small": small, "large": large}
