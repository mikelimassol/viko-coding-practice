## When to use it

When the input is a list of `[start, end]` ranges: bookings, recordings, maintenance windows. Sorting them by start puts every overlap next to each other, so one pass can merge, insert or count them.

## How to spot it

- "Merge", "overlap", "free time", "how many at once".
- Ranges that may touch or nest inside each other.
- A question about the busiest moment, which is a sweep over start and end events.

## Template

```python
def merge(intervals):
    merged = []
    for start, end in sorted(intervals):
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    return merged

def most_at_once(intervals):
    events = sorted([(s, 1) for s, _ in intervals] + [(e, -1) for _, e in intervals])
    busy = best = 0
    for _, change in events:
        busy += change
        best = max(best, busy)
    return best
```

In the sweep, sorting puts `-1` before `+1` at the same time, so a range that ends as another starts doesn't count as overlapping. Check which rule the task wants.

## Common mistakes

- Forgetting to sort first.
- Taking the new end instead of the larger of the two ends, which shrinks a range that contains the next one.
- Getting touching ranges wrong: decide whether `[1, 3]` and `[3, 5]` overlap.
- Changing the input list in place when the caller still needs it.
