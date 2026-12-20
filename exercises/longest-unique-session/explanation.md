## Idea

Keep a window of views in which no page appears twice. When a page comes back, the window has to start just after the earlier view of that page. Remembering where each page was last seen lets the start jump there directly.

## How the code works

1. `last_seen` maps each page to the position of its latest view. `start` is where the current run begins.
2. If the page was last seen inside the current run, move `start` to the position after it.
3. Store the new position of the page.
4. If the run is now longer than the best one, remember its start and length.
5. At the end, cut the best run out of the list.

## Why it is correct

For each view, the code keeps the longest run without repeats that ends there. A run ending at `index` may not go back past the previous view of the same page, and may not go back past the old `start`, because an earlier repeat blocks it. `start` is always the later of the two, so the run is as long as possible. The best of these is the answer.

## Complexity

- **Time:** O(n), with one dictionary lookup per view.
- **Space:** O(n) for the dictionary when all the pages are different.

## Edge cases and easy mistakes

- **A repeat from before the window** doesn't count. Without the check `>= start`, the start would move backwards, as it would in `a b b a` at the last page. This is the most common mistake.
- `get(page, -1)` gives a position before any run for a new page.
- For **equal lengths** the first run stays, because only a longer one replaces it.
- No views give an empty list, because the slice `pages[0:0]` is empty.

## Other approaches

- **A set and two pointers:** remove pages on the left one by one until the repeat is gone. Also O(n), with each page added and removed once. It needs no positions, but moves in smaller steps.
- **Start again from every view:** O(n²) when the runs are long.
