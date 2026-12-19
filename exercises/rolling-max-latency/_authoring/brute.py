"""Slow but obviously correct. It must time out on the large cases."""


def rolling_max_latency(readings, window):
    highest = []
    for index, (now, _) in enumerate(readings):
        recent = [
            latency for second, latency in readings[: index + 1] if now - second < window
        ]
        highest.append(max(recent))
    return highest
