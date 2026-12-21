## When to use it

When you need the smallest or largest item again and again while items keep arriving. Python's `heapq` keeps a list where `heap[0]` is always the smallest; pushing and popping cost O(log n). For the k best of n items, a heap of size k costs O(n log k) instead of sorting everything.

## How to spot it

- "The k largest", "the k closest", "the kth highest so far".
- A stream of values and a question about its middle or its top.
- Repeatedly choosing the next most urgent task.

## Template

```python
import heapq

def k_largest(values, k):
    heap = []  # the k largest so far; heap[0] is the smallest of them
    for value in values:
        if len(heap) < k:
            heapq.heappush(heap, value)
        elif value > heap[0]:
            heapq.heapreplace(heap, value)
    return sorted(heap, reverse=True)
```

`heapq` only has a min-heap. For a max-heap, push `-value`. For ties, push tuples such as `(distance, name)`, so the second field settles the order.

## Common mistakes

- Expecting the heap list to be sorted: only `heap[0]` is guaranteed.
- Pushing items that can't be compared when the first fields tie; add a tie-breaker.
- Sorting the whole input when only k items matter.
- Forgetting to negate back when reading from a max-heap made of negative numbers.
