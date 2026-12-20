## Idea

Somebody who stands on a stair came from one of the stairs a step below. So the number of ways to a stair is the sum of the ways to all the stairs from which one step leads there.

## How the code works

1. `ways[0]` is 1: there is one way to be on the ground, doing nothing.
2. For each stair from the bottom up, add the ways of `stair - size` for every step size that isn't too large.
3. A broken stair keeps 0 ways, so nothing can go through it.
4. The result is the value of the top stair.

## Why it is correct

Every way to a stair has exactly one last step. So the ways can be grouped by the size of that step, and no way is in two groups. All the lower stairs are finished by then, so their numbers are right. A broken stair adds 0 to every sum, which is the same as not being allowed there.

## Complexity

- **Time:** O(n · s) for n stairs and s step sizes.
- **Space:** O(n).

## Edge cases and easy mistakes

- **The ground counts as 1**, not 0. Otherwise, every number would be 0.
- **`size <= stair`** is needed, because a negative index would read from the end of the list.
- **Stepping over a broken stair** is fine.
- **The top stair may be broken.** Then the answer is 0.
- **`broken` as a set:** looking things up in a list for every stair is slow.

## Other approaches

- **Go forwards:** from every stair, add its ways to all the stairs that one step reaches. The same sums in another order.
- **Keep only the last few numbers**, as many as the largest step: less memory.
- **Recursion without storing** counts every single way, which is exponential.
- **Change the order of the loops** and you count combinations instead, where 1 + 2 and 2 + 1 are the same. That is another task.
