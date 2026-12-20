## Idea

A negative multiplier turns the lowest score into the highest. So for every round, keep both the highest and the lowest score of a run that ends there.

## How the code works

1. `high` and `low` are pairs of a score and a length.
2. For each multiplier, there are three options: start a new run, extend the highest, or extend the lowest.
3. The new `high` is the best of them. For the same score, the shorter one is taken. `low` is the smallest score, again with the shorter run on a tie.
4. `best` is replaced by a higher score, or by the same score with fewer rounds.

## Why it is correct

A run that ends here either starts here, or extends one that ended in the round before. The product with a fixed number is largest for the largest or the smallest value, depending on the sign. So these two are the only ones that can lead to a new extreme.

If two runs have the same score, the shorter one can replace the longer one in everything that follows.

## Complexity

- **Time:** O(n).
- **Space:** O(1), apart from scores that can get very long.

## Edge cases and easy mistakes

- **A zero** ends every run. All three options are then 0, and the next round starts again with its own multiplier.
- **Only one negative round:** the result is negative, so `best` must not start at 0.
- **Two negatives** far apart make a high score. Keeping only `high` misses that.
- **Multiplying by 1** makes a run longer for nothing, which is why the length matters.
- **The start value `(1, 0)`** only gives the same run as starting new.

## Other approaches

- **From both sides:** in a part without zeros, the best run starts at its left end or ends at its right end. So two passes with running products find the highest score. The shortest length needs extra care.
- **All runs:** O(n²), a good check.
