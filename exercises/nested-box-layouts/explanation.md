## Idea

Draw the layout from left to right. At each step, you can open a new box or close the one you are in. Only take steps that are allowed, and every drawing that is finished is a correct one.

## How the code works

1. `draw` gets the drawing so far, the number of boxes that haven't been opened, and the current level.
2. When all are opened and closed, the drawing is stored.
3. A box can be opened if there is one left and the level is below `depth`.
4. A box can be closed if one is open.

## Why it is correct

A drawing is correct exactly when no box is closed before it is opened, all are closed at the end, and the level never goes above `depth`. The two conditions ensure this at every step. Every correct drawing can be made in one way only, character by character, so none is missing and none comes twice.

`[` is tried before `]`, so the drawings come out sorted.

## Complexity

- **Time:** O(l · n²) for l layouts with n boxes, since copying the text takes O(n) at each step.
- **Space:** O(n²) besides the result.

## Edge cases and easy mistakes

- **A depth of 1** allows only one layout, with all the boxes side by side.
- **A depth larger than the number of boxes** is the same as no limit.
- **No dead ends:** every drawing that is started can be finished, because open boxes can always be closed. That is why this is fast.
- **Creating all texts and testing them** takes 4^n steps.

## Other approaches

- **A list with `append` and `pop`** instead of new strings: saves the copies, and needs the step back.
- **Split at the first box:** every layout is `[` inner `]` rest. Combine all the inner layouts with all the rests. Good with stored results, but the order has to be sorted afterwards.
