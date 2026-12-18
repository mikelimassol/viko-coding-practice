A hosting company keeps a schedule of maintenance windows. Bringing the servers back up takes time, so there is no point in doing it for a very short break between two windows.

## Your task

Each window is `[start, end]` in minutes. The existing `windows` are sorted and already at least `gap` minutes apart. Add `new_window` and return the updated schedule, sorted by start.

- Windows that overlap are merged into one that covers both.
- Windows with a break of **less than `gap` minutes** between them are merged too. A break of exactly `gap` minutes is long enough to keep them apart.
