## Idea

Every child has four cups: two next to each other in the front row, and the two right behind them. The children sit in alphabetical order, so a child's place in the list gives the position of the cups.

## How the code works

1. The names are sorted. If none are given, the standard class is used.
2. The diagram is split into its two rows.
3. The child at position `idx` owns the cups `2 * idx` and `2 * idx + 1` in both rows.
4. Each letter is translated with the `PLANTS` dictionary. First come the two cups of the front row, then the two behind.
5. `plants` looks the child up in the finished dictionary.

## Why it is correct

The cups are given out in pairs from left to right, so child number `idx` (counted from 0) starts after `idx` pairs, at position `2 * idx`. The same positions hold for the second row, because the rows are equally long.

## Complexity

- **Time:** O(c) to set up for c cups, plus sorting the names. Each lookup is O(1).
- **Space:** O(c).

## Edge cases and easy mistakes

- **The names may come unsorted**, so sort them first. `sorted` makes a copy and leaves the caller's list alone.
- **A garden with fewer cups than children:** slices past the end are empty, so the extra children get no plants.
- **The order** of the four plants matters: front row first, then the back row.

## Other approaches

- **Work it out when asked:** store only the rows, and find the position with `students.index(name) * 2` in `plants`. Less to prepare, and enough for a few questions.
- **`string[2 * i : 2 * i + 2]` on both rows, joined together,** makes the code shorter than two loops.
