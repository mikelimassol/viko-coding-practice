# Time O(signals * lamps), space O(1) besides the result.
def reversed_signal(signals, lamps):
    return [turn_round(signal, lamps) for signal in signals]


def turn_round(signal, lamps):
    turned = 0
    for _ in range(lamps):
        # Take the last lamp off one row, and put it at the end of the other one.
        turned = turned << 1 | signal & 1
        signal >>= 1
    return turned
