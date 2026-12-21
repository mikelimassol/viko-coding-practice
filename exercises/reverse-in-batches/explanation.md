## Idea

Counting from the end, the batches are full, and whatever is left over is at the front. So find the length first, skip the rest at the front, and then reverse one batch after another by moving wagons to its start.

## How the code works

1. The first loop counts the wagons.
2. `before` moves past the `length % size` wagons that don't fill a batch.
3. In each batch, `last` is the wagon that stands first and will be last in the end.
4. `size - 1` times, the wagon behind `last` is taken out and put directly behind `before`.
5. Then `before` moves to `last`, which is the end of this batch and the place before the next.

## Why it is correct

After each move, the wagons taken so far stand in reverse order between `before` and `last`, and the rest follows `last` unchanged. After `size - 1` moves, the whole batch is reversed and still linked to both sides. The remaining wagons after the skip are a multiple of `size`, so every batch is complete.

## Complexity

- **Time:** O(n). One pass counts, and one pass reverses.
- **Space:** O(1).

## Edge cases and easy mistakes

- **The rest is at the front**, not at the end as in the better-known version of this task.
- **A size of 1** changes nothing, because the inner loop doesn't run.
- **A train shorter than one batch** stays as it is.
- **The order of the three links** matters. If `wagon.next` is changed first, the rest of the train is lost.
- The extra node in front is needed when the first batch starts at the first wagon.

## Other approaches

- **Cut out each batch, reverse it, and link it again:** more steps, but each of them is a familiar one.
- **Recursion:** reverse one batch and let a call handle the next. The depth grows with the number of batches.
- **Copy the values into a list:** easy with slices, but O(n) space, and the nodes themselves aren't moved.
