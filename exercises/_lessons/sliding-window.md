## When to use it

When the answer is a contiguous stretch of a list or string. Instead of trying every start and end, keep one window `[left, right]`: grow it on the right, and shrink it on the left whenever it breaks the rule. Each index enters and leaves the window once, so the work is O(n).

## How to spot it

- "Longest", "shortest" or "best" substring or subarray.
- A rule about the window's contents: no repeats, at most k of something, covers every required item.
- Adding an item on the right and removing one on the left both change a running total or count cheaply.

## Template

```python
def longest_without_repeats(text):
    last_seen = {}
    left = best = 0
    for right, char in enumerate(text):
        if last_seen.get(char, -1) >= left:
            left = last_seen[char] + 1  # shrink past the earlier copy
        last_seen[char] = right
        best = max(best, right - left + 1)
    return best
```

For the shortest window that covers a set of needs, grow until it is valid, then shrink while it stays valid, recording the length each time.

## Common mistakes

- Moving `left` backwards: it must only ever move right.
- Checking the rule by rebuilding the window's contents each step, which brings back O(n²).
- Off-by-one window sizes: a window from `left` to `right` holds `right - left + 1` items.
- Forgetting the case where no valid window exists at all.
