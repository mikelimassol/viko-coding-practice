## Idea

Store the words in a trie. A normal letter follows one path. A dot follows all of them, so keep a list of every node that fits the pattern so far.

## How the code works

1. `add` walks along the letters, creates missing nodes, and marks the last one as a word.
2. `count` starts with a list that holds only the root.
3. For a dot, the list becomes all the nodes after all of its nodes.
4. For a letter, it becomes the nodes that this letter leads to.
5. In the end, the nodes that are marked as a word are counted. `True` counts as 1.

## Why it is correct

After `i` characters, the list holds exactly the nodes whose path fits the first `i` characters of the pattern. Each node in a trie has only one path from the root, so it can't be in the list twice. At the end, every marked node is one different word of the right length that fits.

## Complexity

- **Time:** O(l) for `add`. `count` is O(l) without dots. Every dot may multiply the number of nodes by up to 26, but never beyond the number of nodes in the trie at that depth.
- **Space:** O(c) for c letters in all the words.

## Edge cases and easy mistakes

- **The whole word has to fit.** Without the mark for the end of a word, the start of a longer word would be counted.
- **A word that is added twice** ends at the same node, so it counts once.
- **Dots at the start** are the slow case: the search can't narrow down until a letter comes.
- **The list becomes empty** when nothing fits, and stays empty, which gives 0.

## Other approaches

- **Recursion:** for a dot, call the function for every child and add up the results. The same steps, going deep first.
- **Group the words by length** and compare each one with the pattern: simple, and fast enough for small dictionaries.
- **Regular expressions:** a dot already means "any character", but every word has to be tested.
