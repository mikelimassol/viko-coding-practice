## Idea

Go through the 26 letters, and check that each one is in the sentence.

## How the code works

1. `ascii_lowercase` is the alphabet in small letters.
2. The sentence is turned into small letters.
3. `all` is true if every letter was found, and stops at the first one that is missing.

## Why it is correct

A pangram uses every letter at least once, and this is checked letter by letter. Other characters, such as digits and punctuation, are never asked for, so they don't matter.

## Complexity

- **Time:** O(n) for a sentence of n characters: at most 26 searches. `sentence.lower()` is worked out again for every letter. Doing it once before would be faster.
- **Space:** O(n) for the copy in small letters.

## Edge cases and easy mistakes

- **Upper and lower case** count as the same letter.
- **An empty sentence** isn't a pangram.
- **Counting the characters** isn't enough: 26 different characters may include digits.

## Other approaches

- **Sets:** `set(ascii_lowercase) <= set(sentence.lower())` asks whether the alphabet is a subset of the characters. Short, and only one pass.
- **Remove letters from a set** while reading, and stop when it is empty. Good for long texts, because it can stop early.
