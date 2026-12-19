"""Inputs only: the expected values come from solution.py."""

import random


NEW = "store = VersionedConfigStore()"


def get(key, time):
    return {"check": f"store.get({key!r}, {time})"}


def random_script(rng):
    lines = [NEW]
    now = 0
    for _ in range(rng.randint(10, 22)):
        key = rng.choice(["a", "b"])
        choice = rng.random()
        if choice < 0.55:
            lines.append(get(key, rng.randint(0, now + 2)))
            continue
        now += rng.randint(0, 3)
        if choice < 0.85:
            lines.append(f"store.set({key!r}, {rng.randint(0, 99)}, {now})")
        else:
            lines.append(f"store.delete({key!r}, {now})")
    lines += [get("a", time) for time in range(0, now + 2, 3)]
    return {"script": lines}


def generate(seed):
    rng = random.Random(seed)
    samples = [
        {
            "script": [
                NEW,
                'store.set("colour", "red", 10)',
                'store.set("colour", "blue", 20)',
                {"check": 'store.get("colour", 15)'},
                {"check": 'store.get("colour", 20)'},
            ]
        },
        {
            "script": [
                NEW,
                'store.set("limit", 5, 1)',
                'store.delete("limit", 3)',
                {"check": 'store.get("limit", 2)'},
                {"check": 'store.get("limit", 3)'},
            ]
        },
    ]
    small = [
        {"script": [NEW, get("a", 0), 'store.delete("a", 1)', get("a", 1)]},
        {"script": [NEW, "store.set('a', 1, 5)", get("a", 4), get("a", 5)]},
        {"script": [NEW, "store.set('a', 1, 0)", get("a", 1_000_000), get("b", 0)]},
        # Several changes in the same second.
        {
            "script": [
                NEW,
                "store.set('a', 1, 5)",
                "store.set('a', 2, 5)",
                get("a", 5),
                "store.delete('a', 5)",
                get("a", 5),
                "store.set('a', 3, 5)",
                get("a", 5),
                get("a", 4),
            ]
        },
        # Deleted and set again, with the old values still there.
        {
            "script": [
                NEW,
                "store.set('a', 'x', 1)",
                "store.delete('a', 3)",
                "store.set('a', 'y', 6)",
                get("a", 2),
                get("a", 4),
                get("a", 7),
            ]
        },
        # 0 and an empty string are values like any other.
        {
            "script": [
                NEW,
                "store.set('a', 7, 1)",
                "store.set('a', 0, 2)",
                "store.set('b', '', 2)",
                get("a", 2),
                get("b", 3),
            ]
        },
        {
            "script": [
                NEW,
                "other = VersionedConfigStore()",
                "store.set('a', 1, 1)",
                {"check": "other.get('a', 1)"},
            ]
        },
    ]
    small += [random_script(rng) for _ in range(12)]
    # One setting that changes all the time, looked up at every moment.
    large = [
        {
            "script": [
                NEW,
                "for n in range(20_000): store.set('a', n % 97, n * 2)",
                {"check": "sum(store.get('a', n * 2 + 1) for n in range(20_000))"},
            ]
        },
        # Many settings that each change once, looked up long after that.
        {
            "script": [
                NEW,
                "for n in range(19_999): store.set(f'k{n}', n, n * 40)",
                {
                    "check": "sum(store.get(f'k{n}', 1_000_000) for n in range(19_999))"
                },
            ]
        },
    ]
    return {"samples": samples, "small": small, "large": large}
