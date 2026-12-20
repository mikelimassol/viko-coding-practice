## Idea

Hours wait until a warmer reading arrives. A new reading answers all the colder ones that are still waiting, and then starts to wait itself. Those still waiting never rise in temperature, so the ones to answer are always at the end of the list.

## How the code works

1. `waits` starts with `None` for every hour.
2. `waiting` is a stack of hours without an answer yet.
3. Hours without a reading are skipped. They stay `None`, but their positions still count.
4. While the hour on top of the stack is colder than the new reading, remove it and store `hour - colder`.
5. Push the new hour.

## Why it is correct

An hour stays on the stack until the first later reading that is warmer, and that is the answer it gets. It can't be blocked by others: temperatures on the stack never rise from bottom to top, so if the top isn't colder than the new reading, nothing below it is either.

Hours that are left at the end never saw a warmer reading, so `None` is right.

## Complexity

- **Time:** O(n). Each hour is pushed once and removed at most once.
- **Space:** O(n), when the temperatures never rise.

## Edge cases and easy mistakes

- **Equal temperatures** aren't warmer, so the comparison is `<`, not `<=`.
- **Offline hours** count as time that passed. Filtering them out first would make the waits too short.
- Check for `is None`, because a reading of `0` is a real temperature and also counts as false.
- Store positions on the stack, not temperatures, or the distance can't be worked out.

## Other approaches

- **From right to left:** jump along the answers that are already known. If the next hour isn't warmer, skip ahead by its own wait. O(n) without a stack, but the offline hours make it fiddly.
- **Look ahead from every hour:** O(n²) when it keeps getting colder.
