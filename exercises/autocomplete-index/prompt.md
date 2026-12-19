While somebody types in the search box of a website, it suggests what other people have searched for. The suggestions have to appear at once, after every letter.

## Your task

Write the class `AutocompleteIndex`. It starts empty.

| Method | What it does |
|---|---|
| `record(search)` | Remembers that somebody searched for the text `search` |
| `suggest(prefix)` | Returns a list of the **three most frequent searches** that start with `prefix`, the most frequent one first |

- Searches that were recorded equally often are in alphabetical order, as Python sorts strings.
- If fewer than three searches start with `prefix`, return those.
- A search starts with itself, and every search starts with the empty text.

Both methods are called all the time, in any order.
