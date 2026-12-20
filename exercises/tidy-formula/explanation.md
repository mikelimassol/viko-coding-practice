## Idea

Use a stack for the positions of the brackets that are still open. A `)` without a partner is wrong straight away. A `(` is only known to be wrong at the end, when nothing has closed it.

## How the code works

1. `kept` is a list of the characters, so that single ones can be blanked out.
2. A double quote switches `in_text`. Inside a text, everything is skipped.
3. The position of each `(` goes on the stack.
4. A `)` takes the nearest open bracket off the stack. If there is none, it is replaced by an empty string.
5. At the end, the positions still on the stack are blanked as well, and the rest is joined together.

## Why it is correct

Every `)` is matched with the nearest open `(`, as the task says. The brackets that are blanked are exactly the `)` that found an empty stack and the `(` that stayed on it. Nothing else is touched, so spaces and texts stay as they are.

## Complexity

- **Time:** O(n), with one pass and one join.
- **Space:** O(n) for the list and the stack.

## Edge cases and easy mistakes

- **Which `(` is removed** matters. In `"((a)"`, the second one is closed by the `)`, so the first one has to go. A counter without positions would get this wrong.
- **Brackets in a text** stay, and don't open or close anything. The quote itself must be checked before `in_text`, or a text would never end.
- **An unfinished text** runs to the end of the formula.
- Deleting from the string while looping shifts all the later positions. Blanking them avoids that.

## Other approaches

- **Two passes with a counter:** drop the extra `)` from left to right, then the extra `(` from right to left. No stack is needed, but in the second pass the quotes have to be tracked backwards too.
- **Build a new string with `+=`:** may copy the text again at each step. A list and `join` is the safe habit.
