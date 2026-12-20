"""Slow but obviously correct. It must time out on the large cases."""


def join_recordings(clips):
    recordings = []
    for start, end in clips:
        joined = [start, end, 1]
        others = []
        for recording in recordings:
            if recording[0] <= end and start <= recording[1]:
                joined[0] = min(joined[0], recording[0])
                joined[1] = max(joined[1], recording[1])
                joined[2] += recording[2]
            else:
                others.append(recording)
        recordings = others + [joined]
    return sorted(recordings)
