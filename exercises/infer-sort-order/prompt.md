Explorers have found the dictionary of a forgotten language. It is written with the letters that we know, but the words are sorted by an **alphabet with a different order**. The explorers would like to know that order.

## Your task

`words` lists the words of the dictionary in their order. Return a string with **every letter that is in the words**, each one once, in an order that explains how the words are sorted.

- The words are compared as in any dictionary: the first letter that is different decides. If there is none, the shorter word comes first. The same word may be in the list several times in a row.
- If several orders are possible, return the one that comes **first in our own alphabet**, when the whole strings are compared.
- If no order explains the list, because the dictionary has a mistake, return `None`.
