"""Slow but obviously correct. It must time out on the large cases."""


def nearest_depots(depots, van, k):
    chosen = []
    for _ in range(k):
        best = None
        for number, (x, y) in enumerate(depots):
            distance = (x - van[0]) ** 2 + (y - van[1]) ** 2
            if number not in chosen and (best is None or (distance, number) < best):
                best = (distance, number)
        chosen.append(best[1])
    return chosen
