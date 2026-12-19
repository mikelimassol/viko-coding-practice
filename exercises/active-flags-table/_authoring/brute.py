"""Slow but obviously correct. It must time out on the large cases."""


def active_flags_table(loads, ranges):
    totals = []
    for first, last in ranges:
        total = 0
        for setting in range(first, last + 1):
            for flag, load in enumerate(loads):
                if setting // 2**flag % 2 == 1:
                    total += load
        totals.append(total)
    return totals
