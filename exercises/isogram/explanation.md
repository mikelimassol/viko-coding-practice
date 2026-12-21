## Idea

An isogram repeats no letter. Put the letters into a set, which drops repeats. If the set is as large as the list of letters, nothing was repeated.

## How the code works

1. The list comprehension keeps only the letters, in lower case.
2. `set` removes the duplicates.
3. Comparing the two lengths gives the answer.

## Why it is correct

A set has one entry for each different letter. It is smaller than the list exactly when at least one letter appears more than once.

## Complexity

- **Time:** O(n).
- **Space:** O(n) for the list. The set has at most as many entries as the alphabet has letters.

## Edge cases and easy mistakes

- **Upper and lower case** are the same letter: `Alphabet` is not an isogram.
- **Spaces and hyphens** may be repeated, as in `six-year-old`. That is why only letters are kept.
- **An empty text** is an isogram.

## Other approaches

- **Stop at the first repeat:** go through the letters, and return `False` as soon as one is already in the set. Faster for long texts with an early repeat. With only 26 letters, it looks at 27 letters at most.
- **Sort and compare neighbours:** O(n log n), with no set.
- **`string.count(char)` for each letter:** short, but O(n²).
