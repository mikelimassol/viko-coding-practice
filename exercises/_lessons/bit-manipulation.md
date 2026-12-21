## When to use it

When numbers are best seen as rows of bits: flags packed into one integer, or values that cancel out in pairs. XOR (`^`) is the key tool: `x ^ x == 0` and `x ^ 0 == x`, and the order doesn't matter. It solves some problems in O(1) extra memory where a set would need O(n).

## How to spot it

- "Every value appears twice except one".
- A missing number from a known range.
- Flags, masks, or reversing and counting bits.

## Template

```python
def unpaired(values):
    result = 0
    for value in values:
        result ^= value  # pairs cancel out
    return result

def missing(values, n):  # values holds 0..n with one number missing
    result = n
    for index, value in enumerate(values):
        result ^= index ^ value
    return result
```

Other handy operations: `x & 1` (is it odd), `x >> 1` (halve), `x & (x - 1)` (drop the lowest set bit), `1 << k` (only bit k set).

## Common mistakes

- Python integers have no fixed width, so a task about 32-bit values needs a mask such as `& 0xFFFFFFFF`.
- Reaching for a set or a sort when O(1) memory is required.
- Operator precedence: `a & b == c` means `a & (b == c)`. Add brackets.
- Forgetting that negative numbers have endless leading ones in Python.
