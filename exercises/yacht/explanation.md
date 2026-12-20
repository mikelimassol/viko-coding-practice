## Idea

Each category is a small rule that turns five dice into a score. Put one function per category into a list, and the number of the category picks the right one.

## How the code works

1. `sum_of_numbers` adds the dice that show one number. `partial` fixes that number for each of the categories from ones to sixes.
2. The other categories have their own function. `Counter` counts how often each number appears.
3. The order of the list is the order of the constants, so `functions[category]` is the matching function. `sum` itself is the one for `CHOICE`.
4. An unknown category raises a `ValueError`.

## Why it is correct

A full house has exactly two different numbers, one three times and one twice, so its counts are the set `{3, 2}`. Four of a kind only needs four equal dice, so five count too. A straight has five different numbers, so comparing it with a set ignores the order.

## Complexity

- **Time:** O(1), because there are always five dice.
- **Space:** O(1).

## Edge cases and easy mistakes

- **Five equal dice aren't a full house**, but they are four of a kind.
- **Four of a kind** scores only the four dice, not the fifth. That is `4 * number`, and not the sum.
- **Straights** score 30, whatever the dice add up to.
- **A category below 0** would count from the end of the list. Only numbers that are too high raise the error here.

## Other approaches

- **The functions themselves as constants:** `YACHT = yacht` and `score(dice, category)` becomes `category(dice)`. Very short. No list has to stay in step with the numbers.
- **A dictionary from category to function** doesn't depend on the order, and refuses unknown and negative categories.
- **A chain of `if`** or a `match` statement works, but puts all the rules into one long function.
