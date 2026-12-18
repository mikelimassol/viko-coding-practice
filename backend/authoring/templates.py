"""Starting points for the files an author fills in."""

PROMPT = """\
TODO: the story, in two or three sentences.

## Your task

TODO: what the function receives and returns, and how ties are settled.
"""

STARTER = """\
def {entrypoint}(items):
    pass
"""

SOLUTION = """\
# Time O(TODO), space O(TODO).
def {entrypoint}(items):
    raise NotImplementedError
"""

BRUTE = '''\
"""Slow but obviously correct. It must time out on the large cases."""


def {entrypoint}(items):
    raise NotImplementedError
'''

GENERATE = '''\
"""Inputs only: the expected values come from solution.py."""

import random


def generate(seed):
    rng = random.Random(seed)
    samples = [
        {{"items": [3, 1, 2]}},
        {{"items": [5]}},
    ]
    # Edge cases first (empty, one item, duplicates, limits), then random ones.
    small = [{{"items": []}}]
    small += [
        {{"items": [rng.randint(-9, 9) for _ in range(rng.randint(2, 8))]}}
        for _ in range(8)
    ]
    # Large enough for brute.py to time out.
    large = [{{"items": [rng.randint(-10**6, 10**6) for _ in range(20_000)]}}]
    return {{"samples": samples, "small": small, "large": large}}
'''
