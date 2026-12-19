"""Slow but obviously correct. It must time out on the large cases."""


from itertools import pairwise, permutations


def team_seating(people, apart):
    seatings = []
    for row in permutations(people):
        row = list(row)
        fits = True
        for a, b in pairwise(row):
            if [a, b] in apart or [b, a] in apart:
                fits = False
        if fits and row <= row[::-1]:
            seatings.append(row)
    return sorted(seatings)
