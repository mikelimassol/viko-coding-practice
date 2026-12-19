During a flood, the water under two bridges is measured again and again. It only ever rises or stays the same, so the readings of each bridge are **sorted from low to high**.

Afterwards, the engineers look at different moments of the flood. For each one, they want the level in the middle of all the readings that both bridges had made by then.

## Your task

`first` and `second` are the readings of the two bridges. Each moment is `[a, b]`: by then, the first bridge had made its first `a` readings, and the second one its first `b`. Return a list with the **median** of these `a + b` readings for each moment.

- The median is the one in the middle when all the readings are sorted together. A level that was read several times counts each time.
- If the number of readings is even, take the **higher** of the two in the middle.
- The moments are in no particular order. There are thousands of them, so putting the readings together each time takes too long.
