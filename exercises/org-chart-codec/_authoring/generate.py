"""Inputs only: the expected values come from solution.py."""

import random


def tree_places(rng, levels, width):
    # Which places hold a node, level by level, with at most width on each.
    places = [True]
    nodes = 1
    for _ in range(levels - 1):
        filled = set(rng.sample(range(2 * nodes), k=min(width, 2 * nodes)))
        places += [place in filled for place in range(2 * nodes)]
        nodes = len(filled)
    return places


def tree(places, values):
    values = iter(values)
    filled = [next(values) if place else None for place in places]
    while filled and filled[-1] is None:
        filled.pop()
    return {"$tree": filled}


def written(data):
    # The tree as a line of Python.
    values = iter(data["$tree"])

    def node(value):
        return None if value is None else [value, None, None]

    top = node(next(values, None))
    waiting = [top]
    for left in values:
        parent = waiting.pop(0)
        parent[1:] = [node(left), node(next(values, None))]
        waiting += [child for child in parent[1:] if child]

    def line(node):
        if node is None:
            return "None"
        return f"TreeNode({node[0]!r}, {line(node[1])}, {line(node[2])})"

    return line(top)


def both_ways(chart):
    return {
        "script": [
            f"chart = {chart}",
            "text = OrgChartCodec().encode(chart)",
            {"check": "isinstance(text, str)"},
            {"check": "OrgChartCodec().decode(text)"},
        ]
    }


def generate(seed):
    rng = random.Random(seed)
    both = "OrgChartCodec().decode(OrgChartCodec().encode({}))"
    samples = [
        {
            "script": [
                "chart = TreeNode('Ann', None, TreeNode('Bob, Jr.'))",
                {"check": both.format("chart")},
            ]
        },
        {"script": [{"check": both.format("None")}]},
    ]
    small = [
        both_ways("None"),
        both_ways("TreeNode('')"),
        both_ways("TreeNode('a', TreeNode('b'))"),
        both_ways("TreeNode('a', None, TreeNode('b'))"),
        both_ways("TreeNode('', TreeNode(''), TreeNode('', TreeNode('')))"),
        both_ways("TreeNode('None', TreeNode('null'), TreeNode('#'))"),
        both_ways("TreeNode('a\\nb', TreeNode(' '), TreeNode('\\n'))"),
        both_ways("TreeNode('1:2', TreeNode('-'), TreeNode('3:-'))"),
        both_ways("TreeNode('12', TreeNode('1'), TreeNode('2'))"),
        both_ways("TreeNode('(a)[b]', TreeNode('{c}'), TreeNode('|,;'))"),
        both_ways("TreeNode('it\\'s', TreeNode('\"x\"'), TreeNode('\\\\'))"),
        both_ways("TreeNode('Zoë', TreeNode('李'), TreeNode('é, ß'))"),
        # A name that looks like an encoded chart.
        {
            "script": [
                "text = OrgChartCodec().encode(TreeNode('a', None, TreeNode('b')))",
                "chart = TreeNode(text, TreeNode(text))",
                "copy = OrgChartCodec().decode(OrgChartCodec().encode(chart))",
                {"check": "copy.val == text and copy.left.val == text"},
                {"check": "copy.right is None and copy.left.left is None"},
            ]
        },
        # As deep as a chart can be.
        {
            "script": [
                "chart = None",
                "for n in range(400): chart = TreeNode(f'P{n}', chart, None) "
                "if n % 2 else TreeNode(f'P{n}', None, chart)",
                {"check": both.format("chart")},
            ]
        },
        # One codec for two charts.
        {
            "script": [
                "codec = OrgChartCodec()",
                "first = codec.encode(TreeNode('a'))",
                "second = codec.encode(TreeNode('b', TreeNode('c')))",
                {"check": "codec.decode(first)"},
                {"check": "codec.decode(second)"},
                {"check": "codec.decode(first)"},
            ]
        },
    ]
    for _ in range(10):
        places = tree_places(rng, rng.randint(2, 5), rng.randint(1, 4))
        names = ["".join(rng.choices("ab ,#\"':1-", k=rng.randint(0, 4))) for _ in places]
        small.append(both_ways(written(tree(places, names))))
    # Names of 100 characters. The text is compared, because the chart is too big.
    large = [
        {
            "script": [
                "people = [TreeNode(f'P{n:099}') for n in range(20_000)]",
                "for n in range(1, 10_000): people[n - 1].left = people[2 * n - 1]; "
                "people[n - 1].right = people[2 * n]",
                "text = OrgChartCodec().encode(people[0])",
                "copy = OrgChartCodec().decode(text)",
                {"check": "copy is not people[0]"},
                {"check": "OrgChartCodec().encode(copy) == text"},
                {"check": "copy.left.right.val == people[4].val"},
            ]
        }
    ]
    return {"samples": samples, "small": small, "large": large}
