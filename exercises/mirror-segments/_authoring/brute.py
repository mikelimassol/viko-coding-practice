"""Slow but obviously correct. It must time out on the large cases."""

from itertools import combinations


def mirror_segments(beads, shortest):
    ways = []
    for count in range(len(beads)):
        for cuts in combinations(range(1, len(beads)), count):
            edges = [0, *cuts, len(beads)]
            pieces = [beads[a:b] for a, b in zip(edges, edges[1:])]
            if all(p == p[::-1] and len(p) >= shortest for p in pieces):
                ways.append(pieces)
    return sorted(ways)
