## Idea

Walk to the place just before the part that has to be reversed. Then take the songs of that part one at a time, and put each one at its start. After the last, the part is in reverse order.

## How the code works

1. `front` is an extra node before the first song. `before` takes `first` steps from it.
2. If the playlist ends before that, it is returned unchanged.
3. `moved_back` is the first song of the part. It slowly moves to the end of it.
4. `last - first` times, the song after `moved_back` is taken out and put directly after `before`.
5. If the playlist ends earlier, the loop stops.

## Why it is correct

After `i` moves, the first `i + 1` songs of the part stand in reverse order after `before`, with `moved_back` at their end. Everything after it is still untouched. So the list is always complete, and after the last move the part is reversed and linked on both sides.

## Complexity

- **Time:** O(n), and the walk ends at position `last`.
- **Space:** O(1).

## Edge cases and easy mistakes

- **`first` is 0:** the first node changes. The extra node handles this, and `front.next` is returned and not `songs`.
- **`first` equals `last`:** nothing moves.
- **`last` after the end:** reverse up to the end.
- **The order of the links:** first take the song out, then link it to the start, then link `before` to it.

## Other approaches

- **Turn the links round** inside the part, and connect both ends afterwards. This is the classic way to reverse a list, with two connections to remember.
- **Put the nodes in a list**, reverse a slice and link them again: O(n) space, and hard to get wrong.
- **Swap values** from both ends of the part: this needs a way back, so it doesn't suit a list with links in one direction.
