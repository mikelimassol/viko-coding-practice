When a power station fails, its neighbours have to do its work, and they are overloaded a minute later. The grid company wants to know how bad an outage can get.

## Your task

`grid` is a map with one string per row. An `x` is a station that has **failed**, an `o` is a station that is **working**, and a `.` is a square without a station. Every minute, all working stations right next to a failed one, **above, below, left or right**, fail at the same time.

Return `[minutes, working]`:

- `minutes` is how many minutes it takes until **no more stations fail**. It is 0 if nothing happens at all;
- `working` is the number of stations that are still working then.
