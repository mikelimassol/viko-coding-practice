## Idea

XOR of a number with itself is 0, and the order doesn't matter. Everyone who came and left was scanned an even number of times, so their numbers cancel out. What is left is the badge of the person inside.

## How the code works

1. `left_over` starts at 0.
2. Each scan is XORed into it.
3. If the result isn't 0, it is the badge number. Otherwise everybody has left, and `or` returns `None`.

## Why it is correct

XOR can be rearranged freely, so think of equal badge numbers as standing next to each other. Pairs give 0, and 0 changes nothing. Only a badge that was scanned an odd number of times remains, and that is true for at most one person. Badge numbers start at 1, so 0 can only mean that nobody is left.

## Complexity

- **Time:** O(n).
- **Space:** O(1): a single number.

## Edge cases and easy mistakes

- **Several visits a day** make no difference, because each adds two scans.
- **No scans** give `None`.
- **This works for at most one person.** With two people inside, the result would be a mixture of both numbers.
- If 0 were a valid badge, the result couldn't be told apart from an empty office.

## Other approaches

- **A set:** add a badge when it is scanned, and remove it at the next scan. Whoever is left is inside. O(n) space, and it also works for several people. The clearer choice in real code.
- **`functools.reduce(operator.xor, scans, 0)`** writes the loop in one line.
- **`Counter`:** look for an odd count. O(n) space.
- **Sort and look at neighbours:** O(n log n).
