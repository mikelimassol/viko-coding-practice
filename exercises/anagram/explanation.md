## Idea

Two words are anagrams if they use the same letters equally often. Sorting the letters gives the same result for both, so just compare the sorted letters. A word isn't an anagram of itself, so that case is left out.

## How the code works

1. `_letters` turns a word into small letters and sorts them.
2. The list comprehension keeps a candidate if its sorted letters equal those of the word, and the two aren't the same word.
3. The candidates are returned as they were written, in their original order.

## Why it is correct

Sorting forgets the order of the letters and keeps everything else. So the sorted letters are equal exactly when each letter appears the same number of times in both words.

## Complexity

- **Time:** O(c · k log k) for c candidates of up to k letters. The word itself is sorted again for each candidate, and doing it once before the loop would save that.
- **Space:** O(k) for the sorted letters.

## Edge cases and easy mistakes

- **Upper and lower case** don't matter for the comparison, but the result keeps the original spelling.
- **The word itself** isn't an anagram, not even in another case, such as `BANANA` for `banana`.
- **Sets are wrong:** they forget how often a letter appears, so `good` and `dog` would match.

## Other approaches

- **`Counter`:** compare the number of each letter. O(k) per word instead of O(k log k), but for short words sorting is just as fast.
- **Compare the lengths first** to rule out many candidates at once.
- **A dictionary from sorted letters to words** is the best choice if many words are looked up in the same list.
