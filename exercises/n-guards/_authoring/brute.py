"""Slow but obviously correct. It must time out on the large cases."""


from itertools import combinations, permutations


def n_guards(hall):
    count = 0
    for columns in permutations(range(len(hall))):
        guards = list(enumerate(columns))
        if any(hall[row][column] == "#" for row, column in guards):
            continue
        if all(abs(a - c) != abs(b - d) for (a, b), (c, d) in combinations(guards, 2)):
            count += 1
    return count
