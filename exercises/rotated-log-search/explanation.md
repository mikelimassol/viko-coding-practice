## Idea

The log is made of two sorted parts. First find where the oldest entry is, with a binary search of its own. After that, each time falls into exactly one of the two parts, where a normal binary search works.

## How the code works

1. `find_oldest` compares the middle entry with the one at `high`. If the middle is later, the jump back in time is to its right. Otherwise the oldest entry is at the middle or to its left.
2. `log[oldest:]` holds the earlier entries and `log[:oldest]` the later ones.
3. If the time is not after `log[-1]`, the answer is in the earlier part. `bisect_left` with a start position finds it.
4. Otherwise search the later part. If nothing there is late enough, the result is `None`.

## Why it is correct

`log[-1]` is the latest entry of the earlier part. If the time is at or before it, that part has an entry that is late enough, and all of its entries are earlier than those of the other part. So the first match is there. If not, only the later part can have one.

`find_oldest` keeps the oldest entry between `low` and `high`: an entry later than `log[high]` can't be the oldest, and one that isn't rules out everything after it.

## Complexity

- **Time:** O((q + 1) log n) for q times: one search for the oldest entry, and one for each time.
- **Space:** O(1) besides the result.

## Edge cases and easy mistakes

- **No wrap:** `oldest` is 0, the earlier part is the whole log, and the later part is empty, which gives `None` for times that are too late.
- **The name `newest_time`** is the last entry in memory. It is only the newest of all if the log hasn't wrapped.
- Compare the middle with `log[high]`, not `log[low]`: with `log[low]`, a log that hasn't wrapped needs a special case.
- The position in memory is wanted, not the position in time.

## Other approaches

- **One search that shifts positions:** treat position `i` as `(oldest + i) % n`, and search the log as if it were sorted. `bisect_left` takes a `key`, so it can do this too.
- **Build the sorted log** with `log[oldest:] + log[:oldest]`: O(n) once. Fine in practice, if the positions are shifted back.
- **Look at every entry:** O(n) for each time.
