## Idea

A situation is the content of both buckets. Every action leads to another situation. A breadth-first search goes through them in order of the number of actions, so it finds the fewest.

## How the code works

1. The first action is given: fill the starting bucket.
2. `invalid` is the situation that the rules forbid: the starting bucket empty and the other one full.
3. As long as no bucket has the goal, the situation is marked as visited. All the next ones are added to the queue: empty a bucket, fill it, or pour from one into the other.
4. `consolidate` pours as much as there is, or as much as fits.
5. The result is the number of actions, the bucket with the goal, and the content of the other one.

## Why it is correct

The queue is handled from the front, so all the situations with `n` actions come before those with `n + 1`. The first one with the goal has the fewest. There are only finitely many situations, so the search ends. If the queue gets empty, the goal can't be reached.

## Complexity

- **Time:** O(a · b) situations for buckets of sizes a and b. `pop(0)` adds extra time for a long queue, which a `deque` avoids.
- **Space:** O(a · b).

## Edge cases and easy mistakes

- **The first filling counts** as an action.
- **The forbidden situation** depends on which bucket you start with.
- **The goal may be in the other bucket**, so both are checked.
- **Impossible goals:** larger than both buckets, or not a multiple of the greatest common divisor, such as 5 litres from buckets of 6 and 15.

## Other approaches

- **Just follow the rule "fill, pour, empty":** keep pouring from the starting bucket into the other one. Fill the first when it is empty, and empty the second when it is full. Very short, but a goal as large as the second bucket needs its own case.
- **Tuples in a `deque`** instead of strings and lists: the same search in half the code.
