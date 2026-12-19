"""Inputs only: the expected values come from solution.py."""

import random


def walk(rng, grid, length):
    # Letters along a random way through the grid, if it doesn't get stuck.
    row, column = rng.randrange(len(grid)), rng.randrange(len(grid[0]))
    way = [(row, column)]
    while len(way) < length:
        options = [
            (row + down, column + right)
            for down in (-1, 0, 1)
            for right in (-1, 0, 1)
            if 0 <= row + down < len(grid) and 0 <= column + right < len(grid[0])
        ]
        options = [cell for cell in options if cell not in way]
        if not options:
            break
        row, column = rng.choice(options)
        way.append((row, column))
    return "".join(grid[row][column] for row, column in way)


def letters(rng, alphabet, rows, columns):
    return ["".join(rng.choices(alphabet, k=columns)) for _ in range(rows)]


def hunt(grid, words):
    return {"grid": grid, "words": words}


def generate(seed):
    rng = random.Random(seed)
    samples = [
        hunt(["cat", "xro", "dew"], ["crew", "cod", "tore", "two"]),
        hunt(["ab"], ["aba", "ba"]),
    ]
    small = [
        hunt(["a"], []),
        hunt(["a"], ["a", "b", "aa"]),
        hunt(["ab", "cd"], ["abdc", "adbc", "abcda", "dbca"]),
        # Words inside other words.
        hunt(["care"], ["care", "car", "ca", "are", "r", "cars"]),
        hunt(["aaa"], ["aaaa", "aaa", "a", "aa"]),
        hunt(["ab", "ba"], ["abab", "aabb", "abba", "ababa"]),
        hunt(["abc"], ["cba", "ac", "b"]),
        hunt(["a", "b", "c"], ["abc", "cb", "ca"]),
    ]
    for _ in range(12):
        grid = letters(rng, "abcd", rng.randint(2, 4), rng.randint(2, 4))
        words = {walk(rng, grid, rng.randint(2, 6)) for _ in range(3)}
        words |= set(letters(rng, "abcd", 4, rng.randint(2, 5)))
        small.append(hunt(grid, rng.sample(sorted(words), k=len(words))))
    grid = letters(rng, "abcdefghijkl", 50, 50)
    # Thousands of words with only a few beginnings, most of which are in the grid.
    words = set()
    while len(words) < 10_000:
        beginning = walk(rng, grid, 6) if len(words) % 100 == 0 else beginning
        words.add(beginning + "".join(rng.choices("abcdefghijkl", k=2)))
    large = [hunt(grid, rng.sample(sorted(words), k=len(words)))]
    return {"samples": samples, "small": small, "large": large}
