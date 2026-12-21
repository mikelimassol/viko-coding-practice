## Idea

Simulate the kitchen minute by minute. A heap holds the dishes that can be made now, with the most orders on top. A queue holds the dishes that are cooling down. They become ready in the same order in which they were made, so the queue needs no sorting.

## How the code works

1. `Counter` counts the orders of each dish. The heap holds `(-count, dish)`, because Python's heap has the smallest entry on top.
2. At the start of each minute, the first dish of the queue goes back to the heap if its time has come.
3. If nothing is ready, the cook waits, and `None` is added.
4. Otherwise the top dish is made. If it has orders left, it goes into the queue, with the minute in which it is ready again.
5. The plan ends when the heap and the queue are both empty.

## Why it is correct

The heap sorts by the most orders left and then by name, which is the cook's rule. Every dish cools down for the same time, so the one that was made first is ready first. Only one dish is made per minute, so at most one becomes ready per minute, and looking at the first entry is enough.

## Complexity

- **Time:** O(m log d) for a plan of m minutes with d dishes.
- **Space:** O(d) besides the result.

## Edge cases and easy mistakes

- **`minute + cooldown + 1`:** the cooldown is the number of minutes in between, so the dish is ready one minute later than you may think.
- **The negative counts** go up towards 0: `left + 1 < 0` means that there are orders left.
- **A cooldown of 0** lets the same dish follow itself.
- **No waiting at the end:** the loop stops after the last order, because a dish without orders isn't put into the queue.

## Other approaches

- **Look at all the dishes every minute:** O(m · d), simpler, and fine for a small menu.
- **A formula** gives the length of the plan from the most frequent dish, in O(n). It doesn't give the plan itself.
- **Skip the waiting time** by jumping to the next ready minute, if only the length matters.
