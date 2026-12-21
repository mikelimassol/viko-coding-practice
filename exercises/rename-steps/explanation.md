## Idea

Names are places, and each allowed change is a way between two of them. The smallest number of steps is a breadth-first search, round by round. To find the neighbours quickly, sort the names by what is left when one letter is covered.

## How the code works

1. `gaps` covers each letter once: `ANN` gives `_NN`, `A_N` and `AN_`. Two names with the same gap differ in that letter only.
2. `by_gap` lists the names for each gap.
3. `names` holds the names of the current round. For each of them, collect the swapped versions and all the names with the same gaps.
4. Names that haven't been used yet are reached with this number of steps. They form the next round.
5. If the target is among them, return the number of steps. If a round stays empty, there is no way.

## Why it is correct

Each round contains exactly the names that need this many steps and not fewer, so the target is found at its smallest number. A gap is looked up only once: after that, every name in its list has been reached, so a second look would bring nothing new.

## Complexity

- **Time:** O(n · l²) for n names with l letters, because each name has l gaps, and each takes l steps to build.
- **Space:** O(n · l²).

## Edge cases and easy mistakes

- **`start == target`** is 0, even if the name isn't allowed.
- **The target must be allowed.** Otherwise, it is never in `unused`, and the result is `None`.
- **Swapping neighbours** is a step of its own. Leaving it out gives too many steps.
- **Looking at the same gap list again and again** is slow if many names share it. `pop` avoids that.

## Other approaches

- **Try all 26 letters at each place:** O(n · 26 · l²) and no lists, if the names only use a small alphabet.
- **Compare each pair of names:** O(n² · l), simple, but slow for many names.
- **Search from both ends:** much smaller rounds, if the steps can be reversed, as here.
