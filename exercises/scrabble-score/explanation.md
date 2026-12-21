## Idea

Every letter has a fixed value. Look each one up in a dictionary and add the values.

## How the code works

1. `POINTS` maps each small letter to its value.
2. A text with anything other than letters scores 0.
3. Otherwise the word is turned into small letters, and the values are added up.

## Why it is correct

The score of a word is the sum of its letters, in any order. The check at the start makes sure that only letters are looked up, so there is no missing key for English words.

## Complexity

- **Time:** O(n) for a word of n letters.
- **Space:** O(n) for the copy in small letters. The dictionary always has 26 entries.

## Edge cases and easy mistakes

- **Upper case** letters have the same value, so change the case before the lookup.
- **An empty text** scores 0: `"".isalpha()` is `False`.
- `isalpha` is also true for letters such as `é`, which aren't in the dictionary and would raise a `KeyError`.

## Other approaches

- **Group letters by value**, as the task lists them, and turn that into a dictionary with a comprehension. Easier to compare with the rules.
- **`POINTS.get(letter, 0)`** ignores unknown characters, and needs no check. It then gives points to texts that are only partly letters.
- **An `if` chain** over groups of letters works, but is slower and longer.
