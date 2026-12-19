"""Slow but obviously correct. It must time out on the large cases."""


def odd_badge_out(scans):
    for badge in scans:
        times = 0
        for other in scans:
            if other == badge:
                times += 1
        if times % 2 == 1:
            return badge
    return None
