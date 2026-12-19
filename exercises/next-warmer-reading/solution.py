# Time O(n), space O(n).
def next_warmer_reading(readings):
    waits = [None] * len(readings)
    # Hours still waiting for a warmer reading. Their temperatures never rise.
    waiting = []
    for hour, reading in enumerate(readings):
        if reading is None:
            continue
        while waiting and readings[waiting[-1]] < reading:
            colder = waiting.pop()
            waits[colder] = hour - colder
        waiting.append(hour)
    return waits
