"""Inputs only: the expected values come from solution.py."""

import random


def new(capacity):
    return f"cache = LruSessionCache({capacity})"


def get(user):
    return {"check": f"cache.get({user!r})"}


def put(user, session):
    return {"check": f"cache.put({user!r}, {session!r})"}


def random_script(rng):
    users = ["a", "b", "c", "d", "e"]
    lines = [new(rng.randint(1, 4))]
    for number in range(rng.randint(12, 26)):
        choice = rng.random()
        user = rng.choice(users)
        if choice < 0.45:
            lines.append(put(user, number))
        elif choice < 0.85:
            lines.append(get(user))
        else:
            lines.append(f"cache.end({user!r})")
    lines += [get(user) for user in users]
    return {"script": lines}


def generate(seed):
    rng = random.Random(seed)
    samples = [
        {
            "script": [
                new(2),
                put("ana", "s1"),
                put("ben", "s2"),
                get("ana"),
                put("cleo", "s3"),
                get("ben"),
            ]
        },
        {
            "script": [
                new(2),
                put("ana", "s1"),
                put("ben", "s2"),
                "cache.end('ana')",
                put("cleo", "s3"),
                get("ben"),
            ]
        },
    ]
    small = [
        {"script": [new(1), get("a"), "cache.end('a')", put("a", 1), get("a")]},
        {"script": [new(1), put("a", 1), put("b", 2), get("a"), get("b")]},
        # Replacing a session in a full cache removes nobody, and counts as use.
        {
            "script": [
                new(2),
                put("a", 1),
                put("b", 2),
                put("a", 3),
                put("c", 4),
                get("a"),
                get("b"),
            ]
        },
        # Looking for a missing user changes nothing.
        {
            "script": [
                new(2),
                put("a", 1),
                put("b", 2),
                get("x"),
                "cache.end('x')",
                put("c", 3),
                get("b"),
            ]
        },
        # 0 and an empty text are sessions like any other.
        # Users can be numbers, and 0 is one of them.
        {"script": [new(2), put(0, "a"), put(1, "b"), put(2, "c"), get(0)]},
        {"script": [new(2), put("a", 0), put("b", ""), get("a"), put("c", 1)]},
        {
            "script": [
                new(2),
                put("a", 1),
                "cache.end('a')",
                "cache.end('a')",
                put("a", 2),
                put("b", 3),
                get("a"),
                put("c", 4),
            ]
        },
        {
            "script": [
                new(2),
                "other = LruSessionCache(2)",
                put("a", 1),
                {"check": "other.get('a')"},
            ]
        },
    ]
    small += [random_script(rng) for _ in range(12)]
    # A full cache, used in no particular order, and then many new users.
    large = [
        {
            "script": [
                new(10_000),
                "for n in range(10_000): cache.put(n, n + 1)",
                {"check": "sum(cache.get(n * n % 9_973) for n in range(12_000))"},
                "for n in range(0, 10_000, 7): cache.end(n)",
                {"check": "sum(cache.put(n, n) or 0 for n in range(10_000, 24_000))"},
                {"check": "sum(cache.get(n) is None for n in range(10_000))"},
            ]
        }
    ]
    return {"samples": samples, "small": small, "large": large}
