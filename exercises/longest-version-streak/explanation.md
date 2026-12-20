## Idea

Put the versions in a set, so you can ask at once whether one exists. A streak starts at a version whose predecessor is missing. Count upwards only from those, and no streak is counted twice.

## How the code works

1. `stored` is the set of versions, without duplicates.
2. A version with `first - 1` in the set is in the middle of a streak, so skip it.
3. Otherwise count up until the next version is missing.
4. Keep the streak if it is longer than the best, or equally long with higher versions.

## Why it is correct

Every streak has exactly one first version, the one without a predecessor. So each streak is measured once, from its start to its end. Comparing `(length, last)` as a pair first looks at the length, and at the newer versions only for a tie.

## Complexity

- **Time:** O(n). The `while` loop runs only from the start of a streak, so over the whole run it visits each version once.
- **Space:** O(n) for the set.

## Edge cases and easy mistakes

- **Without the check for the predecessor**, one long streak is counted again from each of its versions, which makes it O(n²).
- **Duplicates** disappear in the set. If you sort a list instead, they need to be skipped.
- **Ties** go to the newest versions. The order of a set isn't defined, so "the last one found" isn't a rule you can use.
- **Nothing stored** gives an empty list. A single version is a streak from itself to itself.

## Other approaches

- **Sort, then walk through once:** O(n log n), simple, and in practice just as fast. Handle duplicates and the last streak with care.
- **Union-find** joins neighbouring versions. It is useful when versions are added over time, and too much here.
