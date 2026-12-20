"""Inputs only: the expected values come from solution.py."""

import random


def deep_path(rng, start, length):
    path = start
    while len(path) < length:
        path += "/" + rng.choice("abcdefgh")
    return path


def random_paths(rng):
    names = ["a", "ab", "abc", "b"]
    start = rng.choices(names, k=rng.randint(0, 3))
    paths = []
    for _ in range(rng.randint(2, 5)):
        rest = rng.choices(names, k=rng.randint(1, 3))
        paths.append("/" + "/".join(start + rest))
    return paths


def generate(seed):
    rng = random.Random(seed)
    samples = [
        ["/home/ann/notes.txt", "/home/anna/todo.txt"],
        ["/srv/app/logs/a.log", "/srv/app/logs/old/b.log", "/srv/app/logs/c.log"],
    ]
    small = [
        ["/a"],
        ["/a/b/c"],
        ["/a", "/b"],
        ["/a/x", "/b/x"],
        ["/a/b/c", "/a/b/c"],
        # A file and a folder with the same name, and the other way round.
        ["/a/b", "/a/b/c"],
        ["/a/b/c", "/a/b"],
        ["/a/b/c/d", "/a/b/cd/d", "/a/b/c/e"],
        ["/a/bc/d", "/a/b/d"],
        ["/Docs/a", "/docs/a"],
        # The first two share more than the third does.
        ["/a/b/c/x", "/a/b/c/y", "/a/d/c/x"],
        # The same name again after the paths part.
        ["/a/b/c/d", "/a/x/c/d"],
        ["/my files/a b/1.txt", "/my files/a c/1.txt"],
    ]
    small += [random_paths(rng) for _ in range(12)]
    almost = deep_path(rng, "", 2_800)
    half = deep_path(rng, "", 1_500)
    large = [
        [deep_path(rng, almost, 2_990) + "/file" for _ in range(90)],
        [deep_path(rng, half, 2_990) + "/file" for _ in range(60)],
    ]
    groups = {"samples": samples, "small": small, "large": large}
    return {
        name: [{"paths": paths} for paths in group] for name, group in groups.items()
    }
