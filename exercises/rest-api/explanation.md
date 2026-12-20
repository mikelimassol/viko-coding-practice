## Idea

Keep the users as plain dictionaries, in the same shape in which they are returned. An IOU changes two users, and after each change the opposite debts are cancelled out and the balances worked out again.

## How the code works

1. `get` returns all the users, or those whose names are in the payload. Payloads and answers are JSON text.
2. `POST /add` creates a user without debts, if the name is free.
3. `POST /iou` finds both users. It adds the amount to `owed_by` of the lender and to `owes` of the borrower.
4. `update` goes through every user. If two people owe each other, it keeps only the difference, on the side of the one who still owes.
5. The balance is what others owe the user, minus what the user owes.

## Why it is correct

Both sides of a loan are always changed by the same amount, so they always agree. Cancelling works on the same two numbers for both users, with the roles swapped, so they also agree afterwards. After `update`, nobody is both in `owes` and in `owed_by` of the same user.

## Complexity

- **Time:** O(u + d) for each change, with u users and d debts, because everything is updated. Only the two users involved would need it.
- **Space:** O(u + d).

## Edge cases and easy mistakes

- **Debts that cancel out exactly** must disappear, and not stay as 0.
- **A debt that changes sides:** if A owes B 3 and lends B 10, then B owes A 7.
- **Deleting keys while looping** over a dictionary raises an error. `list(...)` makes a copy of the keys first.
- `database or {...}` replaces an empty dictionary as well as `None`.

## Other approaches

- **A signed amount per pair of users:** positive means owed, negative means owing. Adding an IOU is then one addition on each side, and `owes` and `owed_by` are derived when needed. Much less code, and no cancelling.
- **A dictionary from name to user** finds users in O(1) instead of searching the list.
