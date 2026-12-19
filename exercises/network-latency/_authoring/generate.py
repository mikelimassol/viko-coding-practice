"""Inputs only: the expected values come from solution.py."""

import random


def network(delays, links, start):
    return {"delays": delays, "links": links, "start": start}


def forks():
    # At each of ten forks, the direct link is slower than the way round. After them
    # comes a long line of servers.
    links = []
    for fork in range(10):
        a, b, following = 2 * fork, 2 * fork + 1, 2 * fork + 2
        links += [[a, b, 0], [b, following, 0], [a, following, 2 ** (9 - fork)]]
    links += [[server, server + 1, 1] for server in range(20, 3_020)]
    return network([0] * 3_021, links, 0)


def generate(seed):
    rng = random.Random(seed)
    samples = [
        network([2, 5, 0, 1], [[0, 1, 4], [0, 2, 20], [1, 2, 3]], 0),
        network([3, 9], [[0, 1, 1]], 1),
    ]
    small = [
        network([7], [], 0),
        network([7], [[0, 0, 3]], 0),
        network([1, 1, 1], [], 1),
        network([0, 0, 0], [[0, 1, 0], [1, 2, 0]], 0),
        network([1, 1], [[0, 1, 9], [0, 1, 2], [0, 1, 5]], 0),
        # A slow server on a fast way.
        network([0, 50, 1, 0], [[0, 1, 1], [1, 3, 1], [0, 2, 9], [2, 3, 9]], 0),
        network([1, 2, 3], [[0, 1, 1], [1, 2, 1], [2, 0, 1]], 2),
    ]
    for _ in range(14):
        servers = rng.randint(3, 8)
        links = [
            [rng.randrange(servers), rng.randrange(servers), rng.randint(0, 12)]
            for _ in range(rng.randint(servers, 3 * servers))
        ]
        delays = [rng.choice([0, 1, 2, 9]) for _ in range(servers)]
        small.append(network(delays, links, rng.randrange(servers)))
    links = [
        [rng.randrange(400), rng.randrange(400), rng.randint(0, 1_000)]
        for _ in range(1_500)
    ]
    small.append(network([rng.randint(0, 1_000) for _ in range(400)], links, 0))
    small.append(forks())
    # The fast way leads through every server, and the links are listed backwards.
    servers = 5_000
    order = rng.sample(range(servers), k=servers)
    links = [[a, b, 1] for a, b in zip(order, order[1:], strict=False)]
    for _ in range(15_000):
        i, j = sorted(rng.sample(range(servers), k=2))
        links.append([order[i], order[j], min(1_000, 3 * (j - i) + rng.randint(0, 9))])
    links.reverse()
    delays = [rng.randint(0, 1) for _ in range(servers)]
    large = [network(delays, links, order[0])]
    return {"samples": samples, "small": small, "large": large}
