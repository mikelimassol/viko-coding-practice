## Idea

Handle the guests in the order in which they arrive. Then slots only ever have to be added, when they start, and thrown out, when they are over. A heap with the shortest slot on top gives the answer.

## How the code works

1. `by_start` lists the positions of the slots, sorted by their start.
2. The guests are visited in order of time, but their original position is kept for the result.
3. All slots that have started by then go into the heap as `(length, position, end)`.
4. Slots on top that are already over are removed.
5. The slot that is now on top is the shortest open one. If the heap is empty, the guest gets `None`.

## Why it is correct

Every slot that could be open has started, so it has been put into the heap. A slot that is over for this guest is also over for all later ones, so it can be thrown away for good. Finished slots further down do no harm. They are only checked when they get to the top.

The second part of the entry is the position, so the slot that is first in the list wins a tie.

## Complexity

- **Time:** O((s + g) log(s + g)) for s slots and g guests, with each slot added and removed at most once.
- **Space:** O(s + g).

## Edge cases and easy mistakes

- **At `end` the slot is over**, so it is removed when `end <= time`. At `start` it is open.
- **The result** is in the original order of the guests, not in the order of time.
- **An `if` instead of `while`** when removing leaves finished slots on top.
- Several guests may arrive at the same time, which needs no special care.

## Other approaches

- **Look at all the slots for each guest:** O(s · g), right and simple, but slow.
- **Shortest slot first:** sort the slots by length, and give each one all the guests inside it who have none yet. With sorted times and union-find to skip guests who are done, this is about as fast.
- **A segment tree** over the times can answer guests who arrive in any order. Much more code.
