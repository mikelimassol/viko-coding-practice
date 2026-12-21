## When to use it

When a yes-or-no question flips only once along a sorted range: everything before some point says no, everything after says yes. Halving the range each step finds that point in O(log n). The range can be list positions, or the possible answers themselves.

## How to spot it

- A sorted list, or one sorted in two pieces.
- "The smallest capacity, speed or size that still works", where a bigger value always works if a smaller one does.
- Limits so large that a linear scan of the answers would be too slow.

## Template

```python
def first_true(low, high, works):
    """The smallest value in [low, high] for which works() is true."""
    while low < high:
        middle = (low + high) // 2
        if works(middle):
            high = middle      # middle may be the answer, keep it
        else:
            low = middle + 1   # middle is too small
    return low
```

To search a sorted list, `works(i)` can be `values[i] >= target`, then check that `values[low] == target`. The `bisect` module does the same for lists.

## Common mistakes

- An endless loop from `low = middle` instead of `low = middle + 1`.
- Mixing up the two styles: `while low <= high` with `high = middle - 1`, or `while low < high` with `high = middle`. Pick one and keep to it.
- Searching for the answer without checking that `works` really flips only once.
- Starting `high` too low, so the true answer is outside the range.
