## Idea

Two words that follow each other tell at most one thing: at their first difference, the letter in the first word comes before the one in the second. Collect these rules, and put the letters in an order that keeps all of them.

## How the code works

1. `later` gets an entry for every letter, so that none is forgotten.
2. For each pair of neighbours, the first different letters give a rule. After that, `break`.
3. If there is no difference, the shorter word has to come first. Otherwise the dictionary has a mistake.
4. `earlier` counts for each letter how many must come before it.
5. A heap holds the letters that can come next, and gives the first one in our alphabet. Taking it lowers the counts of the others.

## Why it is correct

If all neighbours are in order, the whole list is. So the rules from the neighbours are enough. A letter is taken only when everything before it has been taken, so all the rules are kept. Always taking the smallest possible letter gives the first order of all. Letters that go round in a circle are never ready, and then no order exists.

## Complexity

- **Time:** O(t) for a total of t letters, plus the work for the rules, which are limited by the size of the alphabet.
- **Space:** O(a²) for a different letters.

## Edge cases and easy mistakes

- **Only the first difference counts.** Later letters say nothing.
- **`["ab", "a"]`** has no difference, but the order is wrong.
- **The set** keeps the same rule from being counted twice. With a list, the rule would also be lowered twice, so what matters is to do both in the same way.
- **Letters without any rule** belong in the result too.

## Other approaches

- **Depth-first search:** put each letter behind everything that comes after it, with three states to find circles. Getting the first order in our alphabet is much harder.
- **Compare all pairs of words:** gives no new rules, and takes O(w²) time.
