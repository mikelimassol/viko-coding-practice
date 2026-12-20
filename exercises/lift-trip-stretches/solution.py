from collections import defaultdict


# Time O(trips), space O(trips).
def count_stretches(trips, target):
    stretches = 0
    floor = 0
    # How often each floor was the start of a trip, without the current trip.
    starts = defaultdict(int)
    for trip in trips:
        start = floor
        floor += trip
        stretches += starts.get(floor - target, 0)
        # Only now, because a stretch has at least two trips.
        starts[start] += 1
    return stretches
