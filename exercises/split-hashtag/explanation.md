## Idea

Start from the back. For each position, find the best way to split the rest of the tag from there on. The first word is tried in all lengths, and what comes after it is already solved.

## How the code works

1. `best[i]` holds the number of words for the rest from `i` on, and the first one of them. For the empty rest, it is `(0, "")`.
2. For each start, try all the words that begin there, up to the length of the longest known one.
3. If the word is known and the rest after it can be split, there is an option with one word more.
4. The smaller option wins: first the fewer words, then the word that comes first in the alphabet.
5. At the end, follow the first words from the start of the tag.

## Why it is correct

The best split after the first word doesn't depend on that word, so the solved rest can be used. All the possible first words are compared.

On a tie in the number of words, the list with the smaller first word comes first. Two different first words at the same place are never equal, so what comes later needn't be compared. For the same first word, the rest is the best one already.

## Complexity

- **Time:** O(n · m²) for a tag of n letters and a longest word of m, because each of the m pieces is copied.
- **Space:** O(n), plus the set of words.

## Edge cases and easy mistakes

- **Taking the longest word first** can lead to a dead end, or to more words.
- **Going from the front** makes the rule for ties harder, because the first words decide.
- **No split:** `best[0]` is `None`.
- **Words can be used again.**

## Other approaches

- **Recursion with `cache`:** "best split from position i on". The same idea, with limited depth.
- **A trie** of the words, walked letter by letter: avoids the copied pieces, and stops as soon as no word fits.
- **Store the whole lists** in `best`: simpler at the end, but it copies much more.
