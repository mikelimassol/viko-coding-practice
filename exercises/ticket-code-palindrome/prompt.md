A theatre prints ticket codes that read the same forwards and backwards, so that a scanner can read them from either side. The old printer sometimes adds **one** extra character.

## Your task

Given the printed `code`, return the code as it should have been:

- If it already reads the same in both directions, return it unchanged.
- Otherwise, remove exactly one character so that it does. If removing either of two different characters works, remove the one that comes **first** in the code.
- If removing one character is not enough, return `None`.
