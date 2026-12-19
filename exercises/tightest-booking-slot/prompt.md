A museum lets people in during time slots, and some of them overlap. A guest who turns up without a booking is put into the **shortest slot that is open** at that moment, so that the long ones stay free for groups.

## Your task

Each slot is `[start, end]`, in minutes since the museum was opened. `times` lists when the guests arrive, in no particular order. Return a list with the **position of the slot** in `slots` for each guest, in the order of `times`.

- A slot is open from `start` until just before `end`. At `end` itself it is **already over**.
- If several open slots are the shortest, return the one that is **first in the list**.
- If no slot is open, the entry is `None`.
- A slot has room for any number of guests.
