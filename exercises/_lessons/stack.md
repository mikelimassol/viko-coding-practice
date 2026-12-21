## When to use it

When the latest unfinished thing must be dealt with first: brackets that must close in order, or items waiting for something larger to come along. A Python `list` with `append` and `pop` is the stack.

## How to spot it

- Nesting: brackets, tags, undo history.
- "The next greater", "the previous smaller" or "how long until" for every item.
- An item can be thrown away for good once a better one arrives after it.

## Template

```python
def days_until_warmer(readings):
    answer = [0] * len(readings)
    waiting = []  # indices whose warmer day is not found yet, temperatures falling
    for day, reading in enumerate(readings):
        while waiting and readings[waiting[-1]] < reading:
            earlier = waiting.pop()
            answer[earlier] = day - earlier
        waiting.append(day)
    return answer
```

This is a monotonic stack: it keeps its values in order by popping whatever the new item settles. Each index is pushed and popped once, so it runs in O(n).

## Common mistakes

- Calling `pop()` on an empty stack. Check `if stack` first.
- Storing values when you later need positions: store indices and look values up.
- Forgetting the items left on the stack at the end; they never found an answer.
- For a stack that must also report its minimum, recomputing `min()` each time instead of storing the minimum with every entry.
