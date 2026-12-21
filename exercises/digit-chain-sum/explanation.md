## Idea

Add the numbers as you would on paper. The lowest digits come first, so a single walk along both lists is enough, with a carry from one place to the next.

## How the code works

1. `front` is an extra node. The result hangs behind it, so the first digit is no special case.
2. The loop goes on as long as there is a digit in one of the lists, or a carry.
3. The digits and the carry are added up. `divmod(total, base)` gives the new carry and the digit to write.
4. The digit becomes a new node at the end.
5. `front.next` is the first real digit.

## Why it is correct

Two digits and a carry are at most `(base - 1) * 2 + 1`, so the carry is never more than 1, and the digit always fits the base. Every place gets the right digit, because everything that comes from lower places is already in the carry.

## Complexity

- **Time:** O(max(a, b)) for numbers of a and b digits.
- **Space:** O(1) besides the result.

## Edge cases and easy mistakes

- **A carry at the very end**, as in 5 + 5, needs one more node. Without `or carry` in the condition it would get lost.
- **Different lengths:** test each list on its own.
- **A digit 0 isn't the end of a number.** Compare the nodes with `None`, and don't test the digits.
- **0 + 0** gives one node with a 0.

## Other approaches

- **Turn both into whole numbers**, add and split again: works in Python, where numbers can be as long as you like. It misses the point of the exercise, and it gets slow for very long numbers.
- **Recursion:** add one place and let the call do the rest. Short, but long numbers go beyond Python's limit for nested calls.
- **Write into the first list** to save memory. The caller's list is then changed.
