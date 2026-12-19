"""Slow but obviously correct. It must time out on the large cases."""


def minimum_truck_capacity(weights, trips, slots):
    count = len(weights)
    # smallest[done]: the capacity needed to move the first `done` parcels.
    smallest = [0] + [None] * count
    for _ in range(min(trips, count)):
        following = [0] + [None] * count
        for done in range(1, count + 1):
            for start in range(max(0, done - slots), done):
                if smallest[start] is not None:
                    needed = max(smallest[start], sum(weights[start:done]))
                    if following[done] is None or needed < following[done]:
                        following[done] = needed
        smallest = following
    return smallest[count]
