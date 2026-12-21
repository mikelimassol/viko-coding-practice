## Idea

An essence with even one note that is too strong can never be used. All the others can be used together without doing any harm. So use all of them, and look at what is reached.

## How the code works

1. `blend` starts with a strength of 0 for every note.
2. An essence is used only if none of its notes is stronger than in the spec.
3. For each note, the blend keeps the stronger of the two values.
4. The result lists the notes that are still weaker than wanted.

## Why it is correct

A blend never gets weaker, so an essence that goes over the spec in one note spoils everything. An essence that stays within it can only help: the strongest value of each note is still within the spec. So using all the allowed essences gives every note the highest strength it can have. A note that is still too weak can't be reached in any other way.

## Complexity

- **Time:** O(e · n) for e essences with n notes.
- **Space:** O(n).

## Edge cases and easy mistakes

- **One note that fits isn't enough:** an essence may hit one note exactly and ruin another.
- **No essence can be used:** all the notes with a wanted strength above 0 stay too weak.
- **A wanted strength of 0** is always reached, because the blend starts at 0.
- **The order of the essences** doesn't matter, so there is nothing to sort.

## Other approaches

- **Only collect the notes that match:** for each allowed essence, add the positions with exactly the right strength to a set. No blend is needed, and it gives the same answer.
- **Try all the combinations** of essences: exponential, and never needed, because using more allowed essences can't hurt.
