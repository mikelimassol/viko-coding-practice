# Time O(n log n) for n clips, space O(n).
def join_recordings(clips):
    recordings = []
    # In the order of their starts, a clip can only belong to the latest recording.
    for start, end in sorted(clips):
        if recordings and start <= recordings[-1][1]:
            latest = recordings[-1]
            # The clip may well end before the recording does.
            latest[1] = max(latest[1], end)
            latest[2] += 1
        else:
            recordings.append([start, end, 1])
    return recordings
