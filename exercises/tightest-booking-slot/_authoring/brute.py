"""Slow but obviously correct. It must time out on the large cases."""


def tightest_booking_slot(slots, times):
    assigned = []
    for time in times:
        shortest = None
        for position, (start, end) in enumerate(slots):
            if start <= time < end and (
                shortest is None or (end - start, position) < shortest
            ):
                shortest = (end - start, position)
        assigned.append(shortest[1] if shortest else None)
    return assigned
