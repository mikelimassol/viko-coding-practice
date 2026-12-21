## Idea

Read each game as two results, one for each team. Count wins, draws and losses per team, and work everything else out from these three numbers when the table is written.

## How the code works

1. `parse_game` splits a line at `;`. A valid line gives both teams with a result: 0 for a win, 1 for a draw, 2 for a loss. `invert_result` turns the first team's result into the second team's.
2. `tally` counts them in a list of three numbers per team.
3. `format_table` sorts by points from high to low, then by name.
4. The format string sets the width of each column.

## Why it is correct

Every game adds one result to each team, so the three counts contain everything the table needs. The games played are their sum, and the points are `3 * wins + draws`. The sort key `(-points, name)` puts higher points first and settles ties by alphabet, in one sort.

## Complexity

- **Time:** O(g + t log t) for g games and t teams.
- **Space:** O(t).

## Edge cases and easy mistakes

- **The result is from the first team's view.** The second team needs the opposite, and a draw stays a draw.
- **Two directions in one sort:** `reverse=True` would also reverse the names. The minus sign only turns the points round.
- **No games:** only the heading is returned.
- **The spaces** must match exactly. Names are padded to 30 characters, and numbers are aligned to the right.
- Lines that aren't valid are skipped.

## Other approaches

- **A small class or dataclass per team**, with properties for the points and the games, is easier to read than positions in a list.
- **`Counter`** per team, with `"win"`, `"draw"` and `"loss"` as keys, avoids the numbers 0, 1 and 2.
- **f-strings** can write the rows: `f"{team:<30} | {games:>2}"`.
