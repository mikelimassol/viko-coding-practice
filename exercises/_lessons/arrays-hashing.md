## When to use it

When you would otherwise compare every item with every other item. A `dict` or `set` remembers what you have already seen, so each question "have I met this before, and where?" costs O(1) instead of a second loop. That turns many O(n²) answers into O(n).

## How to spot it

- The task asks about pairs, duplicates, counts or groups.
- Two items belong together because of a value you can compute: a sum, a sorted spelling, a key.
- The order of the input does not matter, or you only need to look back, never ahead.

## Template

```python
def first_pair(values, target):
    seen = {}  # value -> index where it appeared
    for index, value in enumerate(values):
        wanted = target - value
        if wanted in seen:
            return seen[wanted], index
        seen[value] = index
    return None
```

To group items, build a key for each one and append it to `groups.setdefault(key, [])`. To count, use `collections.Counter`.

## Common mistakes

- Storing the current item before checking for its partner, so an item pairs with itself.
- Using a list as a key: lists are not hashable, so turn them into a `tuple` or a string first.
- Sorting when you only needed counts: sorting costs O(n log n) and can be skipped.
- Forgetting that a `set` loses duplicates when the task needs how many times something appears.
