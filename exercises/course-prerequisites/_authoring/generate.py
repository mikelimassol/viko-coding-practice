"""Inputs only: the expected values come from solution.py."""

import random


def generate(seed):
    rng = random.Random(seed)

    def plan(count, pairs):
        """Courses whose prerequisites always come from earlier in a hidden order."""
        width = len(str(count - 1))
        courses = [f"c{number:0{width}}" for number in range(count)]
        rng.shuffle(courses)
        chosen = set()
        for _ in range(pairs):
            needed, course = sorted(rng.sample(range(count), k=2))
            chosen.add((course, needed))
        prerequisites = [[courses[a], courses[b]] for a, b in sorted(chosen)]
        rng.shuffle(prerequisites)
        return {"courses": rng.sample(courses, k=count), "prerequisites": prerequisites}

    samples = [
        {
            "courses": ["art", "maths", "physics"],
            "prerequisites": [["art", "physics"], ["physics", "maths"]],
        },
        {"courses": ["art", "biology", "chemistry"], "prerequisites": [["art", "chemistry"]]},
    ]
    small = [
        {"courses": ["art"], "prerequisites": []},
        {"courses": ["c", "a", "b"], "prerequisites": []},
        {"courses": ["a", "b"], "prerequisites": [["a", "b"], ["b", "a"]]},
        {"courses": ["a", "b", "c", "d"], "prerequisites": [["b", "c"], ["c", "d"], ["d", "b"]]},
        {
            "courses": ["a", "b", "c", "d"],
            "prerequisites": [["a", "b"], ["a", "c"], ["b", "d"], ["c", "d"]],
        },
    ]
    for _ in range(14):
        count = rng.randint(2, 8)
        case = plan(count, rng.randint(0, 2 * count))
        if case["prerequisites"] and rng.random() < 0.25:
            course, needed = case["prerequisites"][0]
            case["prerequisites"].append([needed, course])
        small.append(case)
    large = [plan(4_000, 8_000)]
    return {"samples": samples, "small": small, "large": large}
