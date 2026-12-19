from collections import Counter, defaultdict
from itertools import pairwise


# Time O(n log n), space O(n).
def use_every_ticket(tickets, start):
    # The destinations from each city, with the first in the alphabet at the end.
    unused = defaultdict(list)
    for origin, destination in sorted(tickets, reverse=True):
        unused[origin].append(destination)

    trip = []
    waiting = [start]
    while waiting:
        city = waiting[-1]
        if unused[city]:
            waiting.append(unused[city].pop())
        else:
            # There is no way on from here, so it comes after all that is still waiting.
            trip.append(waiting.pop())
    trip.reverse()

    # If no trip is possible, the journeys don't fit the tickets.
    journeys = Counter(pairwise(trip))
    if journeys != Counter(map(tuple, tickets)):
        return None
    return trip
