"""Slow but obviously correct. It must time out on the large cases."""


def shared_subsequence(first, second, minutes):
    if not first or not second:
        return 0
    best = max(
        shared_subsequence(first[1:], second, minutes),
        shared_subsequence(first, second[1:], minutes),
    )
    if first[0] == second[0]:
        rest = shared_subsequence(first[1:], second[1:], minutes)
        best = max(best, minutes[first[0]] + rest)
    return best
