## Idea

Give every hand a rank that Python can compare: a category first, then the card values in order of importance. The best hand is the one with the highest rank, and equal ranks are a tie.

## How the code works

1. `card_ranks` turns the cards into numbers from 2 to 14. The 10 is replaced by `T` first, so that every card has two characters.
2. `groups` holds pairs of "how often" and "which value", sorted from high to low. So a pair comes before the single cards.
3. `zip(*groups)` separates them into `counts` and `ranks`. A full house has the counts `(3, 2)`, two pairs have `(2, 2, 1)`.
4. An ace can be low: the ranks `(14, 5, 4, 3, 2)` become `(5, 4, 3, 2, 1)`.
5. The category follows from the counts, and from the checks for a straight and a flush.
6. `allmax` returns all the hands with the highest rank.

## Why it is correct

Tuples are compared from left to right. The category decides first. Within a category, the ranks are sorted by importance: the larger group first, then the higher card. So the triple of a full house is compared before its pair, and the side cards come last, just as in the rules.

## Complexity

- **Time:** O(h) for h hands, because a hand always has five cards.
- **Space:** O(h) if all of them tie.

## Edge cases and easy mistakes

- **The low ace:** `A 2 3 4 5` is the lowest straight. It has to count as 5 high, not as ace high.
- **A straight needs five different values.** Checking only the difference of 4 would accept hands with pairs.
- **Suits never break a tie**, so several hands can win.
- **The 10** has two characters, which is the usual reason for wrong parsing.

## Other approaches

- **One function per category**, tried from the best to the worst: longer, but easier to test on its own.
- **`Counter(card_ranks).most_common()`** counts the groups, but equal counts must still be sorted by value.
- **Lookup tables** are what fast poker programs use.
