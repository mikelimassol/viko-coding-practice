## Idea

Think in rounds. With 0 hops, only relay 0 has the signal. With one more hop, everything within the range of those relays has it, and so on. Each round covers one connected stretch, so it is enough to know how far it goes.

## How the code works

1. `reached` is the furthest relay with the current number of hops, and `further` the furthest with one hop more.
2. The loop goes through the relays in order, and updates `further` with each range.
3. When it gets past `reached`, the round is over. One more hop is needed, and `reached` becomes `further`.
4. If `further` isn't beyond `reached`, the signal is stuck, and the loop ends.

## Why it is correct

A relay can send to any relay within its range, not only to the last one. So everything up to the furthest point can be reached, with no gaps. Each round looks at all the relays that the signal has with `hops` hops, so `further` really is the furthest with one hop more. That is why the number of hops is the lowest.

## Complexity

- **Time:** O(n), with each relay looked at once.
- **Space:** O(1).

## Edge cases and easy mistakes

- **A range of 0** only stops the signal if no other relay reaches beyond it.
- **A range past the end** is limited with `min(..., last)`.
- **A single relay:** the result is `[0, 0]`.
- **Always jumping as far as possible is wrong:** the furthest relay may have a small range, while one before it reaches further. The round looks at all of them.

## Other approaches

- **Dynamic programming:** the lowest number of hops for each relay, from all that reach it. O(n²), and easy to see that it is right.
- **Breadth-first search** over the relays: the same rounds with a queue. Without the idea of stretches, it looks at every pair within range.
