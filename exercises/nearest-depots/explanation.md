## Idea

You only need the `k` smallest distances, not a fully sorted list. A heap of size `k` finds them in one pass, and `heapq.nsmallest` does exactly that.

## How the code works

1. `distance` works out the squared distance between the van and a depot.
2. `nsmallest` goes through the depot numbers and keeps the `k` with the smallest distance.
3. They are returned from the nearest to the furthest.

## Why it is correct

If one distance is smaller than another, so is its square, so the order is the same. The squares are whole numbers when the coordinates are, so there is no rounding, and equal distances are really equal.

`nsmallest` gives the same result as sorting and cutting off after `k`. Sorting in Python keeps equal entries in their original order, so the lower number comes first.

## Complexity

- **Time:** O(n log k) for n depots.
- **Space:** O(k).

## Edge cases and easy mistakes

- **Equal distances:** the numbers go in from low to high, so ties come out right by themselves.
- **`math.dist` or `sqrt`** can round two different distances to the same number, or equal ones to different numbers. It also takes longer.
- **A van at a depot** has a distance of 0, which is fine.
- If `k` is larger than the number of depots, all of them are returned.

## Other approaches

- **Sort everything:** `sorted(range(n), key=distance)[:k]`. O(n log n), very simple, and often fast enough.
- **Your own heap of size `k`** with the furthest depot on top: the version to explain in an interview. Store negative distances, and take care of ties.
- **Quickselect:** O(n) on average to find the `k` nearest, which then have to be sorted.
