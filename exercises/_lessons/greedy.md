## When to use it

When taking the best-looking option at each step is provably safe, so the answer never needs to be revisited. Greedy solutions are short and fast, usually one pass, but you must be able to argue why the local choice can't hurt.

## How to spot it

- "Can you reach", "the fewest jumps", "the best stretch".
- A running total that can be thrown away once it stops helping.
- Sorting the input makes the next choice obvious.

## Template

```python
def best_stretch(changes):
    best = current = changes[0]
    for change in changes[1:]:
        current = max(change, current + change)  # start again if the past only hurts
        best = max(best, current)
    return best

def can_reach_end(jumps):
    furthest = 0
    for index, jump in enumerate(jumps):
        if index > furthest:
            return False
        furthest = max(furthest, index + jump)
    return True
```

## Common mistakes

- Using a greedy rule without a reason; try a small counter-example first.
- Starting the running best at 0 when every value can be negative.
- Ending the scan too early, or one step too late, when counting jumps.
- Reaching for dynamic programming when one running value is enough.
