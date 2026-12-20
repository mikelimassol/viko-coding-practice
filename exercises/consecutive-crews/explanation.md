## Idea

The lowest climber who is left has to be the lowest in a crew, because nobody below could take them in. So that crew is fixed: the next levels in a row. Build it, and continue with what is left.

## How the code works

1. Count how many climbers there are for each level.
2. Go through the levels from low to high.
3. All the climbers who are left on a level start a crew each. That is `crews` crews at once.
4. Each of the next levels must have at least that many climbers, who are taken out. If not, it is impossible.
5. The level is added to the result once for each crew.

## Why it is correct

There is never a choice: at the lowest level that is left, every climber must start a crew of their own. If a level further up is short of climbers, no other division can help. If the loop gets to the end, every climber has been used exactly once.

## Complexity

- **Time:** O(d log d + d · s) for d different levels and crews of s people. Each crew start takes out at least s climbers, so this is at most O(n log n) in total.
- **Space:** O(d).

## Edge cases and easy mistakes

- **The number of climbers must be a multiple of `size`.** The loop notices this by itself, because some crew can't be filled.
- **Several crews at the same level** are handled together. Building them one by one also works.
- **A level that is missing** has a count of 0. A `Counter` returns that without an error.
- **A size of 1** makes everyone a crew of their own.

## Other approaches

- **A heap of levels:** take the lowest, then look for the following ones. The same idea, with more removing.
- **Count the open crews** while going up through the levels: remember how many crews started within the last `size` levels. O(d log d), without the inner loop.
- **Try all divisions:** exponential, and not needed, as each step is forced.
