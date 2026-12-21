## Idea

Split the times into a lower and an upper half. The median is the highest time of the lower half. Two heaps give the highest of the one and the lowest of the other at once.

## How the code works

1. `_lower` holds the lower half with the signs turned round, so that the highest time is on top. `_upper` holds the upper half, with the lowest on top.
2. If both are equally large, the lower half has to grow. The new time goes through `_upper`: `heappushpop` adds it and gives back the lowest, which moves to `_lower`.
3. Otherwise the upper half has to grow, and the new time goes through `_lower` in the same way.
4. `median` reads the top of `_lower`.

## Why it is correct

Two rules always hold: no time in the lower half is higher than any in the upper half, and the lower half has as many times or one more. Passing a new time through the other heap keeps the first rule, because what moves over is always the one right at the border. Taking turns keeps the second.

So with an odd number, the top of the lower half is the one in the middle. With an even number, it is the lower of the two.

## Complexity

- **Time:** O(log n) for `add`, and O(1) for `median`.
- **Space:** O(n), because any time may become the median later.

## Edge cases and easy mistakes

- **The signs:** each time that enters or leaves `_lower` must be turned round. Forgetting one is the usual mistake.
- **No times yet** give `None`.
- **Putting the new time straight into the smaller heap** breaks the first rule, if it belongs to the other half.
- Equal times can be in both halves, which does no harm.

## Other approaches

- **A sorted list with `insort`:** O(n) for `add`, because entries have to move, but very fast in practice for some thousand times.
- **Sort at every question:** O(n log n) each time.
- **Counting**, if the times are small whole numbers: keep how often each appears, and walk to the middle.
