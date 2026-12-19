An app helps people with crossword puzzles. They type the letters they already have, with a dot for each letter that is still missing, and the app tells them how many words would fit.

## Your task

Write the class `WildcardDictionary`. It starts without any words.

| Method | What it does |
|---|---|
| `add(word)` | Adds a word |
| `count(pattern)` | Returns **how many different words** fit the pattern |

- A dot in a pattern stands for **exactly one letter**, whatever it is. Every other character stands for itself.
- The whole word has to fit, not only its beginning.
- A word that was added more than once counts once.
