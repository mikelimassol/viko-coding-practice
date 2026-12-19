A small device keeps its log in a fixed block of memory. When the block is full, new entries overwrite the oldest ones from the start. So the entries are in order of time, except for one place where the newest entry is followed by the oldest.

## Your task

`log` holds the second of each entry, as stored in memory. For each time in `times`, find the **first entry that happened at that second or later**, and return its **position in `log`**, counted from 0. Return the positions in the order of `times`.

- "First" means the earliest in time, not the first in memory.
- If no entry is that late, the result for that time is `None`.
- The log may not have wrapped around yet. Then it is simply in order.
