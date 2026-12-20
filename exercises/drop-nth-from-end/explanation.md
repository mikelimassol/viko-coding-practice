## Idea

Send one pointer `n` steps ahead, and then move both at the same speed. When the one in front reaches the end, the other one is `n` steps before it, which is just where you need to be.

## How the code works

1. `front` is an extra node before the first job.
2. `ahead` takes `n` steps. If the list ends on the way, there are fewer than `n` jobs, and nothing is removed.
3. `before` starts at `front`. Both move on until `ahead` is the last job.
4. `before` is now just in front of the job to remove. Linking past it takes it out.
5. The result is `front.next`.

## Why it is correct

The distance between the pointers stays `n`. The last job is number 1 from the end, so when `ahead` is there, `before` is at number `n + 1`, the node in front of number `n`. A linked list can only remove a node through the one before it, and that is the one we have.

## Complexity

- **Time:** O(n) for the length of the list, in a single pass.
- **Space:** O(1).

## Edge cases and easy mistakes

- **Removing the first job:** `before` is then the extra node, so the same line of code works. Without it, this would need a special case.
- **`n` larger than the list** leaves it unchanged.
- **An empty list:** the first step already reaches the end.
- **One step too many or too few** is the usual mistake. Try it with a list of two.

## Other approaches

- **Count first:** one pass for the length, a second one to position `length - n`. Just as fast in practice, and easier to explain.
- **Store the nodes in a list** and use `nodes[-n - 1]`. Simple, with O(n) space.
- **Recursion** that counts on the way back: elegant, but it needs O(n) space for the calls and is limited in depth.
