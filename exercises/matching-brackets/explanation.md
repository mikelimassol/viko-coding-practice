## Idea

The bracket opened last must be closed first. That is exactly how a stack works: push every opening bracket, and let each closing one take the top off.

## How the code works

1. `counterparts` maps each closing bracket to its opening one.
2. An opening bracket is pushed.
3. For a closing bracket, the stack must not be empty, and the bracket on top must be the matching one. Otherwise the answer is `False`.
4. Other characters are ignored.
5. At the end, everything is paired if the stack is empty.

## Why it is correct

At any moment, the stack holds the brackets that are still open, with the innermost on top. A closing bracket can only close the innermost one, so comparing with the top is the only check needed. If any bracket is left at the end, it was never closed.

## Complexity

- **Time:** O(n), with one step per character.
- **Space:** O(n), when all the characters are opening brackets.

## Edge cases and easy mistakes

- **A closing bracket first**, such as `"]"`: without the check for an empty stack, `pop` raises an `IndexError`.
- **Unclosed brackets**, such as `"{["`: returning `True` at the end instead of `not stack` misses them.
- **Counting isn't enough:** `"([)]"` has the right number of each kind, but is nested wrongly.
- An empty text is paired.

## Other approaches

- **One counter** works when there is only one kind of bracket: it may never go below 0, and must end at 0.
- **Push the closing bracket you expect** instead of the opening one. The check is then just `stack.pop() != char`.
- **Remove `()`, `[]` and `{}` again and again** until nothing changes. Short to write after dropping other characters, but O(n²).
