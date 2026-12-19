"""Slow but obviously correct. It must time out on the large cases."""


def next_warmer_reading(readings):
    waits = []
    for hour, reading in enumerate(readings):
        wait = None
        if reading is not None:
            for later in range(hour + 1, len(readings)):
                if readings[later] is not None and readings[later] > reading:
                    wait = later - hour
                    break
        waits.append(wait)
    return waits
