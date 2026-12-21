## Idea

Answer two questions. Can it be balanced at all? For that, track the lowest and the highest number of brackets that can be open. And how many smudges are needed? That is the number of brackets without a partner.

## How the code works

1. A `(` raises both `lowest` and `highest`, and a `)` lowers both. A `?` can be either or nothing, so it lowers `lowest` and raises `highest`.
2. If `highest` falls below 0, there are too many `)`, whatever the smudges are.
3. `lowest` never goes below 0, because a negative number of open brackets isn't allowed.
4. `unclosed` and `unopened` count the brackets without a partner when all the smudges are ignored.
5. If `lowest` is 0 at the end, the result is the sum of these two.

## Why it is correct

With "nothing" as an option, every number from `lowest` to `highest` can be reached. So a balanced reading exists exactly when the range never disappears and contains 0 at the end.

Pairs among the real brackets need no help. Each bracket that is left over needs a partner, and only a smudge can be that, with one smudge for each. If the printout can be balanced at all, the other smudges can hide nothing. So the sum isn't only needed, but also enough.

## Complexity

- **Time:** O(n).
- **Space:** O(1).

## Edge cases and easy mistakes

- **Having enough smudges isn't enough:** in `"?("`, the smudge is on the wrong side. The range notices that.
- **`lowest` has to be limited after each character**, not only at the end.
- **An empty printout** needs 0.
- **Only smudges:** they can all hide nothing, so the answer is 0.

## Other approaches

- **Two passes:** from the left, check that no `)` is without a partner even if every `?` is a `(`. From the right, do the opposite. This also answers the first question in O(1) space.
- **Two stacks**, for the positions of open brackets and of smudges: match the left-over `(` with later smudges. O(n) space, but easy to follow.
- **Dynamic programming** over the position and the number of open brackets: O(n²). It directly gives the lowest number of smudges.
