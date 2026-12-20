"""Starting points for the files an author fills in."""

from services.explanation import SECTIONS

EXPLANATION = "\n".join(f"## {title}\n\nTODO\n" for title in SECTIONS)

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

CLASS_STARTER = """\
class {entrypoint}:
    def __init__(self):
        pass

    def add(self, item):
        pass
"""

CLASS_SOLUTION = """\
# Time O(TODO) per call, space O(TODO).
class {entrypoint}:
    def __init__(self):
        raise NotImplementedError

    def add(self, item):
        raise NotImplementedError
"""

CLASS_BRUTE = '''\
"""Slow but obviously correct. It must time out on the large cases."""


class {entrypoint}:
    def __init__(self):
        raise NotImplementedError

    def add(self, item):
        raise NotImplementedError
'''

CLASS_GENERATE = '''\
"""Inputs only: the expected values come from solution.py.

A line is run as it is. {{"check": line}} also checks its value, and {{"raises": line}}
the exception it raises.
"""

import random


def script(items):
    lines = ["box = {entrypoint}()"]
    lines += [{{"check": f"box.add({{item}})"}} for item in items]
    return {{"script": lines}}


def generate(seed):
    rng = random.Random(seed)
    samples = [script([3, 1, 2]), script([5, 5])]
    # Edge cases first (empty, one item, duplicates, limits), then random ones.
    small = [script([0])]
    small += [
        script([rng.randint(-9, 9) for _ in range(rng.randint(2, 8))])
        for _ in range(8)
    ]
    # Large enough for brute.py to time out. One line can do all the work.
    large = [
        {{
            "script": [
                "box = {entrypoint}()",
                "for n in range(100_000): box.add(n)",
                {{"check": "box.add(0)"}},
            ]
        }}
    ]
    return {{"samples": samples, "small": small, "large": large}}
'''
