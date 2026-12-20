## Idea

Store the last ticket number of each player. These numbers never go down, so a binary search finds the player whose range contains the drawn number. There is no need to write down every ticket.

## How the code works

1. `accumulate` adds up the tickets. The running total after each player is their last ticket number.
2. `winner` checks that the number exists: from 1 up to the last number of all.
3. `bisect_left` finds the first player whose last number is at least the drawn one.
4. The name at the same position is returned.

## Why it is correct

A player owns the numbers from just after the previous player's last number up to their own. So the first player whose last number is not below the drawn number is the owner.

Someone without tickets has the same last number as the player before. `bisect_left` stops at the first of equal values, so they are never chosen. If they come first, their last number is 0, which is below every valid number.

## Complexity

- **Time:** O(n) to set up, and O(log n) for each draw, with n players.
- **Space:** O(n), however many tickets there are.

## Edge cases and easy mistakes

- **Numbers start at 1**, so 0 isn't a ticket. Without the check, `bisect_left` would give a player for 0 as well.
- **Numbers above the total** would give a position outside the list.
- **`bisect_right` would be wrong**: a player's own last number would go to the next one.
- Nobody has tickets: the total is 0, and every number raises the error.

## Other approaches

- **A list with one entry per ticket:** O(1) per draw, but the memory grows with the number of tickets, which may be millions.
- **Subtract along the list** for each draw: O(n), fine for a single one.
- **The alias method** draws at random in O(1) after O(n) setup, but it has no ticket numbers, so it doesn't fit here.
- With players who come and go, a Fenwick tree keeps both changes and draws at O(log n).
