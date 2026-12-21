## When to use it

When the answer for position i can be built from the answers for a few earlier positions, and a plain recursion would solve the same smaller problems over and over. Store each answer once and reuse it.

## How to spot it

- "How many ways", "the most you can get", "the fewest steps", along a line of items.
- Each item is a choice: take it or skip it, step one or step two.
- A recursive solution exists but is exponential.

## Template

```python
def best_haul(values):  # no two neighbours may both be taken
    take = skip = 0     # best totals up to the previous item
    for value in values:
        take, skip = skip + value, max(take, skip)
    return max(take, skip)
```

Start by writing the rule in words: "the best up to i is the larger of ...". Then decide the starting values, and which earlier answers each step needs; often that is only one or two variables, not a whole list.

## Common mistakes

- Wrong starting values, especially for empty input or a single item.
- Filling the table in an order where a needed answer isn't ready yet.
- Keeping the whole table when only the last two entries are used.
- For the longest increasing run in O(n log n), confusing the helper list of tails with the actual sequence.
