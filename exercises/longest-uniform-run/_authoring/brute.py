"""Slow but obviously correct. It must time out on the large cases."""


def longest_uniform_run(bulbs, spares):
    best = [0, 0]
    for start in range(len(bulbs)):
        for colour in set(bulbs):
            end = start
            swapped = 0
            while end < len(bulbs):
                swapped += bulbs[end] != colour
                if swapped > spares:
                    break
                end += 1
            if end - start > best[1]:
                best = [start, end - start]
    return best
