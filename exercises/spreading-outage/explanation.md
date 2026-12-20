## Idea

All the failed stations spread at the same time, so start with all of them at once. Each round of the search is one minute, and only stations that failed in the last minute can reach new ones.

## How the code works

1. `working` holds the positions of the working stations, and `failed` those of the failed ones.
2. In each round, look at the four neighbours of every station in `failed`. A working one is removed from `working` and added to `failing`.
3. If nothing new has failed, return the minutes and the number of stations that are left.
4. Otherwise a minute has passed, and the new ones are the start of the next round.

## Why it is correct

By round `m`, exactly the stations have failed whose distance to the nearest failed one is at most `m`. Older ones can't reach anything new, because all their neighbours failed in an earlier round. The search ends at the first minute in which nothing happens, and that minute isn't counted.

## Complexity

- **Time:** O(rows · columns), because each station is in one round at most.
- **Space:** O(rows · columns).

## Edge cases and easy mistakes

- **The last minute:** the round without changes must not be counted. Adding 1 before the check gives one too many.
- **No failed station at all:** 0 minutes, and all are still working.
- **No working stations:** 0 minutes and 0.
- **A separate search from each failed station** gives wrong times, unless you keep the smallest.

## Other approaches

- **One queue with `(position, minute)`:** the usual version, in which the largest minute is the answer. The same speed.
- **Go over the whole grid every minute:** easy, but O((rows · columns)²) if the outage winds through a long path.
