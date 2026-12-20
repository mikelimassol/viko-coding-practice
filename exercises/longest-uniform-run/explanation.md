## Idea

In a stretch of the chain, keep the most common colour and swap all the others. The stretch works if the number of bulbs to swap is at most `spares`. Slide a window along the chain: grow it on the right, and shrink it on the left whenever it needs too many spares.

## How the code works

1. `counts` holds how often each colour appears in the window. The window runs from `start` up to, but not including, `end`.
2. Each new bulb is added to the window.
3. The window needs `end - start - max(counts.values())` swaps. While that is more than `spares`, remove the bulb on the left.
4. If the window is longer than the best one, store it.

## Why it is correct

Adding a bulb never reduces the number of swaps a stretch needs, and removing one never increases it. So once a window starting at `start` is too expensive, every longer one with the same start is as well, and `start` never has to move back. After shrinking, the window is the longest valid one that ends at this bulb, so the longest of all is seen.

Only a strictly longer window replaces the best, so the one that starts first wins a tie.

## Complexity

- **Time:** O(n · c) for c different colours. Each bulb enters and leaves the window once, and `max` looks at up to c counts. With 26 letters that is effectively O(n).
- **Space:** O(c).

## Edge cases and easy mistakes

- **No bulbs** gives `[0, 0]`.
- **More spares than needed:** the whole chain can have one colour. You don't have to use all of them.
- `end` starts at 1 here, so the length is `end - start`. With positions starting at 0, it would need `+ 1`.
- The most common colour can change while the window shrinks, so it is worked out again each time.

## Other approaches

- **Never shrink the window:** keep the highest count ever seen, and move `start` by one at most per step. This is O(n) whatever the number of colours, but it is harder to explain, because the window may be invalid in between.
- **One window per colour:** count only the other bulbs. It is also O(n · c) and very simple, but the ties between colours need care.
- **All stretches:** O(n²), too slow for long chains.
