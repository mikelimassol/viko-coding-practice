## When to use it

When the state needs two numbers: a cell in a grid, a position in each of two strings, or an item and a remaining budget. Each table entry is built from neighbours that were filled earlier.

## How to spot it

- Paths through a grid, moving only right and down.
- Comparing two strings: common subsequence, edit cost.
- Choosing items under a limit, where each item is used at most once or any number of times.

## Template

```python
def common_length(a, b):
    rows, cols = len(a), len(b)
    table = [[0] * (cols + 1) for _ in range(rows + 1)]
    for i in range(1, rows + 1):
        for j in range(1, cols + 1):
            if a[i - 1] == b[j - 1]:
                table[i][j] = table[i - 1][j - 1] + 1
            else:
                table[i][j] = max(table[i - 1][j], table[i][j - 1])
    return table[rows][cols]
```

An extra row and column of zeros stands for an empty prefix, which removes most edge cases.

## Common mistakes

- Building the table with `[[0] * cols] * rows`, which repeats one row object.
- Mixing up the table's indices with the strings' indices (off by one).
- For counting combinations of coins, looping over amounts outside and coins inside, which counts the same coins in different orders.
- Keeping the whole table when one or two rows are enough.
