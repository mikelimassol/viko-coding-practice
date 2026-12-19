"""Slow but obviously correct. It must time out on the large cases."""


def reversed_signal(signals, lamps):
    return [look_for(signal, lamps) for signal in signals]


def look_for(signal, lamps):
    for number in range(2**lamps):
        if all(
            number // 2**lamp % 2 == signal // 2 ** (lamps - 1 - lamp) % 2
            for lamp in range(lamps)
        ):
            return number
