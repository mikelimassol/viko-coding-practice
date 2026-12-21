## When to use it

When the input is sorted, or has two ends that move towards each other. Two indices walk through the list together, and each step moves the one that can only make things better. Every item is visited once, so the scan is O(n) with O(1) extra memory.

## How to spot it

- A sorted list and a question about pairs or triples with a given sum.
- A string or list that is read from both ends at once, such as a palindrome check.
- Moving one end can only increase a value, and moving the other can only decrease it.

## Template

```python
def pair_with_sum(values, target):  # values is sorted
    left, right = 0, len(values) - 1
    while left < right:
        total = values[left] + values[right]
        if total == target:
            return left, right
        if total < target:
            left += 1   # the only way to make the sum bigger
        else:
            right -= 1  # the only way to make it smaller
    return None
```

For triples, fix the first item in a loop and run the pair search on the rest.

## Common mistakes

- Using `left <= right` and pairing an item with itself.
- Reporting the same triple twice: skip values equal to the one you just used.
- Running it on unsorted input. Sort first, and remember that sorting loses the original indices.
- Moving both pointers at once when only one of them is justified.
