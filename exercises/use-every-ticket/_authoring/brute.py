"""Slow but obviously correct. It must time out on the large cases."""


def use_every_ticket(tickets, start):
    # Each entry is a trip so far, and the tickets that are left.
    waiting = [([start], sorted(tickets))]
    while waiting:
        trip, left = waiting.pop()
        if not left:
            return trip
        # The last one added is the first one tried.
        for number in reversed(range(len(left))):
            origin, destination = left[number]
            if origin == trip[-1]:
                waiting.append(
                    ([*trip, destination], left[:number] + left[number + 1 :])
                )
    return None
