"""Slow but obviously correct. It must time out on the large cases."""


def output_without_one(start, factors):
    shown = []
    for removed in range(len(factors)):
        parts = start
        for machine, factor in enumerate(factors):
            if machine != removed:
                parts = parts * factor % 10_000
        shown.append(parts)
    return shown
