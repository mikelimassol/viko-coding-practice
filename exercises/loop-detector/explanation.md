## Idea

Let two buses drive along the route, one stop at a time and two stops at a time. If the route ends, the fast one gets to the end. If there is a loop, the fast one catches the slow one inside it. The meeting point then leads to the start of the loop.

## How the code works

1. `slow` moves one step and `fast` two. If `fast` reaches the end, there is no loop.
2. If they are the same node, there is one.
3. `loop_start` walks from the first stop and from the meeting point, one step at a time. They meet at the start of the loop, and the steps are counted.
4. `loop_length` goes round once and counts.

## Why it is correct

In the loop, the fast bus comes one step closer each time, so it can't jump past the slow one and must meet it.

At the meeting, `slow` has made `s` steps and `fast` has made `2s`. The difference, `s`, is a whole number of rounds. Now let one pointer start at the beginning, while the other goes on from the meeting point, `s` steps ahead. When the first one enters the loop, the second one is a whole number of rounds ahead, so it is at the same place.

## Complexity

- **Time:** O(n) for n stops.
- **Space:** O(1).

## Edge cases and easy mistakes

- **Compare the nodes with `is`, not their values:** different stops may have the same number.
- **The loop may start at the first stop.** Then the position is 0.
- **A loop of one stop** points to itself, and has length 1.
- Check both `fast` and `fast.next`, or the second step fails at the end.

## Other approaches

- **A dictionary from node to position:** walk until a node comes up again. The position is stored, and the length is the difference. Much easier to get right, with O(n) space.
- **Brent's algorithm** finds the length of the loop first and takes fewer steps, but it is harder to remember.
