## Idea

Looking for each word on its own repeats a lot of work, because many words start in the same way. Put all the words into one trie, and walk through the grid and the trie at the same time. A path in the grid that isn't the start of any word is given up at once.

## How the code works

1. `prefixes` is a trie of nested dictionaries. The key `END` marks a complete word, and stores it.
2. `cells` maps each position to its letter.
3. `follow` looks at a cell. If its letter can't come next, it returns.
4. If a word ends here, it is stored in `found` and removed from the trie.
5. The cell is marked as taken, all the neighbours are tried, and the letter is put back.
6. If nothing is left below a letter, it is deleted from the trie.

## Why it is correct

Every possible path is tried from every cell, as long as it matches the start of a word. So each word that can be found is found. A cell is blocked only while the current path uses it, so no word uses a cell twice, and other words can still use it later.

Removing words that have been found only saves work, because they are already in `found`.

## Complexity

- **Time:** O(c · 8^l) in the worst case for c cells and words of up to l letters. In practice it is far less, because most paths end after a letter or two.
- **Space:** O(w) for w letters in all the words, plus the depth of a path.

## Edge cases and easy mistakes

- **Put the letter back** after trying the neighbours. Forgetting it is the classic mistake.
- **The loop also visits the cell itself.** It is blocked at that moment, so nothing happens.
- **Cells outside the grid** aren't in `cells`. `get` returns `None`, which is never a key in the trie.
- **One word may be the start of another**, so the search must go on after a match.
- **A long run of equal letters** is slow without deleting finished branches.

## Other approaches

- **Search for each word separately:** simple, and fine for a few words. With many words, the same paths are walked again and again.
- **A set of all the prefixes** instead of a trie: easier to write, but every step builds a new string.
- **Compare the letter counts first:** a word that needs more of a letter than the grid has can be skipped.
