## Idea

Every third song comes from the back, in reverse order. So cut off the last third, reverse it, and weave it into the rest: two songs from the front, one from the back.

## How the code works

1. Count the songs. `length // 3` of them come from the back. If that is 0, nothing changes.
2. Walk to the last song that stays in the front part, and cut the list there.
3. Reverse the second part by turning its links round. `classics` is then its first song.
4. Go through the front part. After every second song, put in one of the classics.

## Why it is correct

The new order takes two songs from the front and one from the back, again and again. So of every three songs, one comes from the back. With one or two left over, they are taken from the front, which is why the number is rounded down. The songs from the back are used from the last one forwards, which is exactly the reversed second part.

## Complexity

- **Time:** O(n), with a few passes.
- **Space:** O(1), because only links are changed.

## Edge cases and easy mistakes

- **Cut the list** with `end.next = None`. Without it, the front part still leads into the second part, and the result has a loop.
- **One or two songs**, or none, stay as they are.
- **The line with three assignments:** Python works out the right side first. Then `node.next` is set before `node` changes. Swapping their order on the left breaks it.
- Test lengths 3, 4 and 5, because the remainder changes where the list is cut.

## Other approaches

- **Put the nodes in a list** and take them from both ends with two positions, or use a `deque`: O(n) space and much simpler.
- **Find the cut with two pointers** at different speeds instead of counting. One pass fewer, but the right place is harder to see for thirds than for halves.
