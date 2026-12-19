"""Slow but obviously correct. It must time out on the large cases."""


def loop_detector(route):
    visited = []
    stop = route
    while stop is not None:
        for position, earlier in enumerate(visited):
            if earlier is stop:
                return [position, len(visited) - position]
        visited.append(stop)
        stop = stop.next
    return None
